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


# اجعلها False فقط عندما تريد الكتابة الفعلية على الملفات ورفعها لـ GitHub
# يمكن أيضًا ضبطها عبر متغيرات البيئة (مفيد لـ GitHub Actions):
#   DRY_RUN=false        للكتابة الفعلية على الملفات
#   AUTO_GIT_PUSH=true   لرفع التعديلات تلقائيًا بعد الكتابة
DRY_RUN = _env_flag("DRY_RUN", True)
AUTO_GIT_PUSH = _env_flag("AUTO_GIT_PUSH", False)

# ------------------------------------------------------------------------------
# مزود الذكاء الاصطناعي: أي واجهة متوافقة مع OpenAI Chat Completions
#
# الخيار 1 (موصى به — مجاني بدون بطاقة بنكية): Google AI Studio — Gemini
#   احصل على المفتاح من: https://aistudio.google.com/apikey
#
# الخيار 2: Groq — https://console.groq.com/keys
#   ملاحظة مهمة: موديل llama-3.3-70b-versatile أصبح متاحًا لحسابات Enterprise
#   فقط، فلن يعمل مع المفتاح المجاني. على الحساب المجاني استخدم:
#   openai/gpt-oss-20b أو openai/gpt-oss-120b أو llama-3.1-8b-instant
#   مع LLM_API_URL="https://api.groq.com/openai/v1/chat/completions"
#
# ضع المفتاح في متغير البيئة LLM_API_KEY ولا تكتبه داخل هذا الملف أبدًا.
# ------------------------------------------------------------------------------
LLM_API_URL = os.environ.get(
    "LLM_API_URL",
    "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
)
# يمكن إدخال أكثر من موديل مفصولة بفواصل: يجرّبها السكربت بالترتيب،
# فإذا واجه موديلًا محمّلًا زائدًا (خطأ 503 "high demand") أو موقوفًا
# (خطأ 404 مثل "no longer available to new users") انتقل تلقائيًا للتالي.
# إضافة لذلك يكتشف السكربت تلقائيًا الموديلات المتاحة لمفتاحك من نقطة
# /models المتوافقة مع OpenAI ويضيفها في نهاية السلسلة احتياطًا،
# فلا يفشل النشر عند تغيير Google لأسماء الموديلات أو إيقاف قديم منها.
# (Google نفسها توصي حاليًا بـ gemini-3.5-flash-lite في رسائل خطأها.)
LLM_MODEL = os.environ.get(
    "LLM_MODEL",
    "gemini-3.5-flash-lite,gemini-3.1-flash-lite",
)
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
ATTEMPTS_PER_MODEL = 2  # محاولات لكل موديل عند 429/5xx قبل الانتقال إلى الموديل التالي
RETRY_DELAY_SECONDS = int(os.environ.get("LLM_RETRY_DELAY", "20"))  # الثواني بين المحاولات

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


def _model_rank(name: str) -> int:
    """ترتيب التفضيل: عائلة flash-lite أولًا ثم flash ثم بقية الموديلات."""
    if "flash-lite" in name:
        return 0
    if "flash" in name:
        return 1
    return 2


def _model_version_key(name: str) -> tuple:
    """أحدث رقم نسخة أولًا (مثل gemini-3.5 قبل gemini-2.5)."""
    nums = tuple(-int(x) for x in re.findall(r"\d+", name))
    return nums if nums else (0,)


def list_available_models() -> list:
    """يستعلم نقطة /models المتوافقة مع OpenAI عن الموديلات المتاحة لهذا المفتاح."""
    if "/chat/completions" not in LLM_API_URL:
        return []
    models_url = LLM_API_URL.rsplit("/chat/completions", 1)[0] + "/models"
    req = Request(models_url, headers={"Authorization": f"Bearer {LLM_API_KEY}"}, method="GET")
    try:
        with urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(
            f"⚠️ تعذر جلب قائمة الموديلات من المزود ({exc}) — سيُعتمد على القائمة المحددة فقط.",
            file=sys.stderr,
        )
        return []
    # نستبعد موديلات ليست لمحادثات نصية (تضمينات، صور، صوت…)
    excluded = ("embedding", "imagen", "veo", "tts", "aqa", "chirp", "whisper", "learnlm")
    ids = []
    for item in data.get("data", []):
        mid = str(item.get("id", "")).strip()
        if mid.startswith("models/"):
            mid = mid[len("models/"):]
        low = mid.lower()
        if mid and mid not in ids and not any(word in low for word in excluded):
            ids.append(mid)
    ids.sort(key=lambda m: (_model_rank(m), _model_version_key(m)))
    return ids


def build_model_chain() -> list:
    """الموديلات المحددة في LLM_MODEL أولًا، ثم الموديلات المكتشفة احتياطًا."""
    chain = [m.strip() for m in LLM_MODEL.split(",") if m.strip()]
    discovered = list_available_models()
    if discovered:
        print(
            f"🔍 اكتشف السكربت {len(discovered)} موديلًا متاحًا لمفتاحك — ستُجرّب احتياطًا بعد المحددة.",
            file=sys.stderr,
        )
    for mid in discovered[:10]:
        if mid not in chain:
            chain.append(mid)
    return chain


def call_llm_strict(source_text: str) -> dict:
    if not LLM_API_KEY:
        fail("مفتاح LLM_API_KEY غير مضبوط في متغيرات البيئة.")

    user_prompt = (
        "حوّل المادة المصدرية التالية إلى كائن JSON وفق التعليمات الصارمة فقط:\n\n"
        f"{source_text.strip()}"
    )

    models = build_model_chain()
    if not models:
        fail("لا يوجد موديل محدد في LLM_MODEL.")
    print(f"🤖 سلسلة الموديلات المجرّبة بالترتيب: {' → '.join(models)}", file=sys.stderr)

    errors = []
    raw_body = ""
    succeeded = False
    for model in models:
        payload = {
            "model": model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": STRICT_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        }
        for attempt in range(1, ATTEMPTS_PER_MODEL + 1):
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
                    raw_body = resp.read().decode("utf-8")
                succeeded = True
                break
            except Exception as exc:
                code = getattr(exc, "code", None)
                detail = ""
                if hasattr(exc, "read"):
                    try:
                        detail = exc.read().decode("utf-8", "replace")[:400]
                    except Exception:
                        pass
                error_text = f"[{model}] {exc}" + (f" | تفاصيل المزود: {detail}" if detail else "")
                # المفتاح مرفوض: لا فائدة من تجربة موديل آخر — المشكلة في LLM_API_KEY
                if code in (401, 403):
                    fail(f"المفتاح مرفوض من المزود (رمز {code}) — تحقق من صحة LLM_API_KEY. {error_text}")
                errors.append(error_text)
                retriable = code is None or code == 429 or (500 <= code < 600)
                if attempt < ATTEMPTS_PER_MODEL and retriable:
                    print(
                        f"⚠️ المحاولة {attempt} للموديل {model} فشلت (رمز {code}) — إعادة المحاولة بعد {RETRY_DELAY_SECONDS} ثانية…",
                        file=sys.stderr,
                    )
                    time.sleep(RETRY_DELAY_SECONDS)
                    continue
                # نفدت محاولات هذا الموديل — ننتقل إلى الموديل التالي في السلسلة
                print(
                    f"⚠️ الموديل {model} غير متاح حاليًا (رمز {code}) — الانتقال إلى الموديل التالي…",
                    file=sys.stderr,
                )
                break
        if succeeded:
            break

    if not succeeded:
        tried = "، ".join(models)
        last_errors = " || ".join(errors[-3:])
        fail(
            "تعذر الاتصال بمزود الذكاء الاصطناعي عبر كل الموديلات المجرّبة "
            f"({tried}). آخر الأخطاء: {last_errors}"
        )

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

    # نقرأ نطاق الأسماء (namespace) من الملف نفسه حتى ندعم
    # https:// أو http:// أو ملفًا بدون نطاق أسماء إطلاقًا.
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
    content_list = [p.strip() for p in draft.get("content", []) if isinstance(p, str)]

    source_url = os.environ.get("SOURCE_URL", "").strip()
    if source_url and content_list:
        content_list[-1] = f"{content_list[-1]} (المصدر: {source_url})"

    article = {
        "id": next_id,
        "title": draft.get("title", "").strip(),
        "category": draft.get("category", "").strip(),
        "image": f"images/news-{next_id}.jpg",
        "date": today_str,
        "featured": False,
        "excerpt": draft.get("excerpt", "").strip(),
        "content": content_list,
    }


    validate_article_object(article, existing_ids)

    updated_news = [article] + data["news"]
    updated_news_json = json.dumps({"news": updated_news}, ensure_ascii=False, indent=2) + "\n"
    json.loads(updated_news_json)  # تحقق نهائي من صلاحية النص النهائي

    updated_sitemap_xml = update_sitemap_xml(next_id)
    ET.fromstring(updated_sitemap_xml)  # تحقق نهائي من صلاحية XML النهائي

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
