import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.request import Request, urlopen

# ==============================================================================
# الإعدادات الأساسية (عدّل القيم حسب بيئتك)
# ==============================================================================
REPO_DIR = "."  # مسار مجلد مستودع Football-news
NEWS_FILE = os.path.join(REPO_DIR, "news.json")
SITEMAP_FILE = os.path.join(REPO_DIR, "sitemap.xml")
BACKUP_DIR = os.path.join(REPO_DIR, ".backups")

BASE_URL = "https://mylifesdream9.github.io/Football-news/"
ALLOWED_CATEGORIES = {
    "أخبار عاجلة",
    "سوق الانتقالات",
    "الدوريات الأوروبية",
    "أخبار اللاعبين",
}


def _env_flag(name: str, default: bool) -> bool:
    """قراءة متغير بيئة منطقي (true/false) مع إبقاء القيمة الافتراضية."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in {"0", "false", "no", "off"}


DRY_RUN = _env_flag("DRY_RUN", True)
AUTO_GIT_PUSH = _env_flag("AUTO_GIT_PUSH", False)

# ------------------------------------------------------------------------------
# مزود الذكاء الاصطناعي والنماذج الاحتياطية (Fallback Models)
#
# يمكنك ضبط النماذج عبر متغير البيئة LLM_MODELS مفصولة بفاصلة، مثل:
#   LLM_MODELS="gemini-3.5-flash-lite,gemini-3.5-flash,gemini-3.1-flash"
# أو إبقاء LLM_MODEL للبدء به كأول نموذج تلقائياً.
# ------------------------------------------------------------------------------
LLM_API_URL = os.environ.get(
    "LLM_API_URL",
    "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
)
LLM_MODEL = os.environ.get("LLM_MODEL", "gemini-3.1-flash-lite").strip()
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
MAX_ATTEMPTS = int(os.environ.get("MAX_ATTEMPTS", "2"))  # محاولات لكل نموذج قبل الانتقال للبديل


def get_model_candidates() -> list:
    """بناء قائمة مرتبة من النماذج: الأساسي أولاً ثم النماذج الاحتياطية."""
    env_models = os.environ.get("LLM_MODELS", "").strip()
    candidates = []

    if LLM_MODEL:
        candidates.append(LLM_MODEL)

    if env_models:
        for m in env_models.split(","):
            m_clean = m.strip()
            if m_clean and m_clean not in candidates:
                candidates.append(m_clean)
    else:
        # نماذج احتياطية افتراضية محدّثة على Gemini في حال عدم تحديد LLM_MODELS
        default_fallbacks = [
            "gemini-3.5-flash-lite",
            "gemini-3.5-flash",
            "gemini-3.1-flash",
        ]
        for m in default_fallbacks:
            if m not in candidates:
                candidates.append(m)

    return candidates


# ==============================================================================
# تعليمات النظام الصارمة والحازمة للنموذج
# ==============================================================================
STRICT_SYSTEM_PROMPT = """أنت محرر أخبار رياضية صارم ومقيد بقواعد لا تقبل الاستثناء.
مهمتك تحويل المادة المصدرية المقدمة إليك إلى كائن خبر واحد بصيغة JSON فقط يطابق المخطط المطلوب حرفياً.

القواعد الحازمة (أي مخالفة تُعد فشلاً كاملاً):
1. ممنوع منعاً باتاً اختلاق أو تخمين أي معلومة: لا تضف نتائج مباريات، أو أرقام صفقات، أو مدة عقود، أو إصابات، أو مواعيد، أو تصريحات غير موجودة صراحة في المصدر. إذا نقصت معلومة جوهرية، اكتب "غير مذكور في المصدر" ولا تخمّن.
2. التزم باللغة العربية الفصحى الواضحة والمهنية، وابتعد عن الحشو أو العناوين المضللة.
3. أعد كائن JSON واحداً فقط دون أي شرح أو نص قبله أو بعده، ودون علامات ```json.
4. يجب أن يحتوي الكائن على المفاتيح التالية بالضبط:
   - "title": نص واضح ومباشر (من 35 إلى 110 أحرف).
   - "category": يجب أن يكون أحد القيم المسموحة فقط: "أخبار عاجلة"، "سوق الانتقالات"، "الدوريات الأوروبية"، "أخبار اللاعبين".
   - "excerpt": ملخص دقيق من جملة أو جملتين (من 80 إلى 240 حرفاً) يطابق الوقائع فقط.
   - "content": مصفوفة من 3 إلى 5 فقرات نصية، كل فقرة لا تقل عن 90 حرفاً، وكل معلومة فيها مستمدة من المصدر فقط.
"""


def fail(msg: str) -> None:
    print(f"❌ فشل صارم: {msg}", file=sys.stderr)
    sys.exit(1)


def validate_date(date_str: str) -> str:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return date_str
    except ValueError:
        fail(f"صيغة التاريخ غير صحيحة: {date_str} (المطلوب YYYY-MM-DD)")


def _request_model(model_name: str, user_prompt: str) -> str:
    payload = {
        "model": model_name,
        "temperature": 0.1,
        "messages": [
            {"role": "system", "content": STRICT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }

    last_error = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        req = Request(
            LLM_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {LLM_API_KEY}",
            },
            method="POST",
        )
        try:
            with urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8")
        except Exception as exc:
            code = getattr(exc, "code", None)
            detail = ""
            if hasattr(exc, "read"):
                try:
                    detail = exc.read().decode("utf-8", "replace")[:400]
                except Exception:
                    pass
            last_error = f"{exc}" + (f" | تفاصيل المزود: {detail}" if detail else "")
            retriable = code == 429 or (code is not None and 500 <= code < 600)
            if attempt < MAX_ATTEMPTS and retriable:
                print(
                    f"⚠️ [{model_name}] المحاولة {attempt} فشلت (رمز {code}) — إعادة المحاولة بعد 10 ثوانٍ…",
                    file=sys.stderr,
                )
                time.sleep(10)
                continue
            raise RuntimeError(last_error)

    raise RuntimeError(last_error)


def call_llm_strict(source_text: str) -> dict:
    if not LLM_API_KEY:
        fail("مفتاح LLM_API_KEY غير مضبوط في متغيرات البيئة.")

    user_prompt = (
        "حوّل المادة المصدرية التالية إلى كائن JSON وفق التعليمات الصارمة فقط:\n\n"
        f"{source_text.strip()}"
    )

    models_to_try = get_model_candidates()
    raw_body = ""
    errors_summary = []

    for idx, model_name in enumerate(models_to_try, start=1):
        print(f"🤖 تجربة النموذج ({idx}/{len(models_to_try)}): {model_name}", file=sys.stderr)
        try:
            raw_body = _request_model(model_name, user_prompt)
            print(f"✅ نجح الاتصال بالنموذج: {model_name}", file=sys.stderr)
            break
        except Exception as exc:
            err_msg = f"[{model_name}] -> {exc}"
            errors_summary.append(err_msg)
            if idx < len(models_to_try):
                print(
                    f"🔄 تعذّر استخدام النموذج {model_name}، التحويل إلى النموذج الاحتياطي التالي…",
                    file=sys.stderr,
                )
            else:
                fail("تعذر الاتصال بجميع النماذج المتاحة:\n" + "\n".join(errors_summary))

    try:
        api_json = json.loads(raw_body)
        content_str = api_json["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        fail(f"استجابة المزود غير متوقعة: {exc}")

    # إزالة أي أسوار كود لو وُجدت رغم المنع
    content_str = re.sub(r"^```(?:json)?\s*|\s*```$", "", content_str, flags=re.MULTILINE).strip()

    try:
        parsed = json.loads(content_str)
    except json.JSONDecodeError as exc:
        fail(f"المخرج ليس JSON صالحاً: {exc}")

    if not isinstance(parsed, dict):
        fail("المخرج يجب أن يكون كائن JSON وليس مصفوفة أو نصاً.")

    return parsed


def validate_article_object(article: dict, existing_ids: set) -> None:
    required_keys = {"id", "title", "category", "image", "date", "featured", "excerpt", "content"}
    missing = required_keys - set(article.keys())
    if missing:
        fail(f"حقول مفقودة في كائن الخبر: {sorted(missing)}")

    if not isinstance(article["id"], int) or article["id"] <= 0 or article["id"] in existing_ids:
        fail(f"قيمة id غير صالحة أو مكررة: {article['id']}")

    if not isinstance(article["title"], str) or not (35 <= len(article["title"].strip()) <= 110):
        fail("طول العنوان title خارج الحدود المسموحة (35 إلى 110 أحرف).")

    if article["category"] not in ALLOWED_CATEGORIES:
        fail(f"تصنيف غير مسموح: {article['category']}")

    if not isinstance(article["image"], str) or not re.match(r"^images/news-\d+\.(jpg|jpeg|png|webp)$", article["image"]):
        fail(f"مسار الصورة غير مطابق للنمط المعتمد: {article['image']}")

    validate_date(article["date"])

    if not isinstance(article["featured"], bool):
        fail("حقل featured يجب أن يكون true أو false.")

    if not isinstance(article["excerpt"], str) or not (80 <= len(article["excerpt"].strip()) <= 240):
        fail("طول الملخص excerpt خارج الحدود المسموحة (80 إلى 240 حرفاً).")

    if not isinstance(article["content"], list) or not (3 <= len(article["content"]) <= 5):
        fail("حقل content يجب أن يكون مصفوفة من 3 إلى 5 فقرات.")

    for idx, para in enumerate(article["content"], start=1):
        if not isinstance(para, str) or len(para.strip()) < 90:
            fail(f"الفقرة رقم {idx} قصيرة جداً أو ليست نصاً.")


def load_news_safely() -> dict:
    if not os.path.exists(NEWS_FILE):
        fail(f"ملف {NEWS_FILE} غير موجود.")
    try:
        with open(NEWS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        fail(f"تعذر قراءة أو تحليل {NEWS_FILE}: {exc}")

    if not isinstance(data, dict) or "news" not in data or not isinstance(data["news"], list):
        fail("بنية news.json يجب أن تحتوي على مفتاح 'news' بقائمة أخبار.")

    return data


def update_sitemap_xml(article_id: int) -> str:
    if not os.path.exists(SITEMAP_FILE):
        fail(f"ملف {SITEMAP_FILE} غير موجود.")

    try:
        tree = ET.parse(SITEMAP_FILE)
    except Exception as exc:
        fail(f"تعذر قراءة {SITEMAP_FILE}: {exc}")

    root = tree.getroot()
    new_loc = f"{BASE_URL}article.html?id={article_id}"

    if root.tag.startswith("{"):
        ns_uri = root.tag[1:root.tag.index("}")]
        ET.register_namespace("", ns_uri)
        url_tag = f"{{{ns_uri}}}url"
        loc_tag = f"{{{ns_uri}}}loc"
        freq_tag = f"{{{ns_uri}}}changefreq"
        prio_tag = f"{{{ns_uri}}}priority"
    else:
        url_tag, loc_tag, freq_tag, prio_tag = "url", "loc", "changefreq", "priority"

    for loc_el in root.iter(loc_tag):
        if (loc_el.text or "").strip() == new_loc:
            fail(f"الرابط موجود مسبقاً في sitemap.xml: {new_loc}")

    url_el = ET.SubElement(root, url_tag)
    loc_sub = ET.SubElement(url_el, loc_tag)
    loc_sub.text = new_loc

    freq_sub = ET.SubElement(url_el, freq_tag)
    freq_sub.text = "daily"

    prio_sub = ET.SubElement(url_el, prio_tag)
    prio_sub.text = "0.8"

    ET.indent(tree, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(tree.getroot(), encoding="unicode") + "\n"


def create_backups() -> None:
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for path in (NEWS_FILE, SITEMAP_FILE):
        if os.path.exists(path):
            shutil.copy2(path, os.path.join(BACKUP_DIR, f"{os.path.basename(path)}.{stamp}.bak"))


def git_commit_and_push(article_id: int, title: str) -> None:
    try:
        subprocess.run(["git", "add", NEWS_FILE, SITEMAP_FILE], cwd=REPO_DIR, check=True)
        subprocess.run(
            ["git", "commit", "-m", f"Add news #{article_id}: {title[:50]}"],
            cwd=REPO_DIR,
            check=True,
        )
        subprocess.run(["git", "push"], cwd=REPO_DIR, check=True)
        print("✅ تم رفع التعديلات إلى GitHub بنجاح.")
    except subprocess.CalledProcessError as exc:
        fail(f"فشل تنفيذ أوامر Git: {exc}")


def main() -> None:
    if len(sys.argv) < 2:
        fail('الاستخدام: python publish_news.py "نص المصدر الموثوق للخبر"')

    source_text = sys.argv[1]
    data = load_news_safely()

    existing_ids = {
        item["id"] for item in data["news"] if isinstance(item, dict) and isinstance(item.get("id"), int)
    }
    next_id = (max(existing_ids) + 1) if existing_ids else 1
    today_str = datetime.now().strftime("%Y-%m-%d")

    draft = call_llm_strict(source_text)
    article = {
        "id": next_id,
        "title": draft.get("title", "").strip(),
        "category": draft.get("category", "").strip(),
        "image": f"images/news-{next_id}.jpg",
        "date": today_str,
        "featured": False,
        "excerpt": draft.get("excerpt", "").strip(),
        "content": [p.strip() for p in draft.get("content", []) if isinstance(p, str)],
    }

    validate_article_object(article, existing_ids)

    updated_news = [article] + data["news"]
    updated_news_json = json.dumps({"news": updated_news}, ensure_ascii=False, indent=2) + "\n"
    json.loads(updated_news_json)

    updated_sitemap_xml = update_sitemap_xml(next_id)
    ET.fromstring(updated_sitemap_xml)

    if DRY_RUN:
        print("🟡 وضع المعاينة (DRY_RUN = True) — لم يتم تعديل الملفات بعد.")
        print(json.dumps(article, ensure_ascii=False, indent=2))
        return

    create_backups()

    with open(NEWS_FILE, "w", encoding="utf-8") as f:
        f.write(updated_news_json)

    with open(SITEMAP_FILE, "w", encoding="utf-8") as f:
        f.write(updated_sitemap_xml)

    print(f"✅ تم تحديث news.json و sitemap.xml بنجاح للخبر رقم #{next_id}.")

    if AUTO_GIT_PUSH:
        git_commit_and_push(next_id, article["title"])


if __name__ == "__main__":
    main()
