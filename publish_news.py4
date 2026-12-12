import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from urllib.request import Request, urlopen

# ==============================================================================
# الإعدادات الأساسية (عدّل القيم حسب بيئتك)
# ==============================================================================
REPO_DIR = "."  # مسار مجلد مستودع Football-news
NEWS_FILE = os.path.join(REPO_DIR, "news.json")
SITEMAP_FILE = os.path.join(REPO_DIR, "sitemap.xml")
BACKUP_DIR = os.path.join(REPO_DIR, ".backups")

from urllib.parse import quote

TODAY = datetime.now().strftime("%Y-%m-%d")
FEED_FILE = os.path.join(REPO_DIR, "feed.xml")
ARTICLES_DIR = os.path.join(REPO_DIR, "news")
SITE_NAME = "ميدان الكرة"
SITE_PAGES = ["about.html", "editorial-policy.html", "privacy-policy.html", "contact.html"]
AUTHOR_NAME = os.environ.get("AUTHOR_NAME", "فريق تحرير ميدان الكرة")
SITE_DESC_SHORT = "أخبار كرة القدم واللاعبين والانتقالات لحظة بلحظة"
MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


BASE_URL = "https://mylifesdream9.github.io/Football-news/"
ALLOWED_CATEGORIES = {
    "أخبار عاجلة",
    "سوق الانتقالات",
    "الدوريات الأوروبية",
    "أخبار اللاعبين",
}

# خريطة التصنيف إلى كلاس اللون في CSS (نفس خريطة script.js)
CATEGORY_CLASS_MAP = {
    "أخبار عاجلة": "cat-urgent",
    "سوق الانتقالات": "cat-transfers",
    "الدوريات الأوروبية": "cat-leagues",
    "أخبار اللاعبين": "cat-players",
}

# أيقونات أزرار المشاركة (نفس أيقونات script.js حرفياً)
ICON_FB = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>'
ICON_X = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>'
ICON_TG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.03.01-.14-.065-.198s-.174-.037-.249-.022c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg>'
ICON_WA = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>'
ICON_LINK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'
ICON_CHECK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'

# سكربت داخلي لتفعيل زر نسخ الرابط في الصفحات الثابتة
# (script.js لا يعمل هنا لأن الصفحة بلا id=articleContent، لذا نكرر منطق النسخ ذاتياً)
COPY_SCRIPT_TEMPLATE = """<script>
    (function () {
      var btn = document.getElementById('copyLink');
      if (!btn) return;
      var url = "__URL__";
      var iconLink = "__LINK__";
      var iconCheck = "__CHECK__";
      function done() {
        btn.classList.add('copied');
        btn.innerHTML = iconCheck;
        btn.setAttribute('title', 'تم نسخ الرابط');
        setTimeout(function () {
          btn.classList.remove('copied');
          btn.innerHTML = iconLink;
          btn.setAttribute('title', 'نسخ رابط الخبر');
        }, 1800);
      }
      btn.addEventListener('click', function () {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(done, function () {
            window.prompt('انسخ رابط الخبر يدوياً:', url);
          });
        } else {
          var tmp = document.createElement('textarea');
          tmp.value = url;
          document.body.appendChild(tmp);
          tmp.select();
          try { document.execCommand('copy'); done(); } catch (_) { window.prompt('انسخ رابط الخبر يدوياً:', url); }
          tmp.remove();
        }
      });
    })();
  </script>
"""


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



# ==============================================================================
# توليد الصفحات الثابتة لكل خبر + خريطة موقع نظيفة + خلاصة RSS
# ==============================================================================

def html_escape(value) -> str:
    return (str(value).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;"))


def ar_format_date(iso: str) -> str:
    try:
        d = datetime.strptime(iso, "%Y-%m-%d")
        return f"{d.day} {MONTHS_AR[d.month - 1]} {d.year}"
    except ValueError:
        return iso


def article_url(article: dict) -> str:
    if article.get("url"):
        return BASE_URL + article["url"]
    return f"{BASE_URL}article.html?id={article['id']}"


def pick_related(news: list, article: dict, count: int = 3) -> list:
    same = [n for n in news if n.get("id") != article.get("id") and n.get("category") == article.get("category")]
    others = [n for n in news if n.get("id") != article.get("id") and n.get("category") != article.get("category")]
    same.sort(key=lambda n: n.get("date", ""), reverse=True)
    others.sort(key=lambda n: n.get("date", ""), reverse=True)
    return (same + others)[:count]


def related_card_html(item: dict, depth: str) -> str:
    if item.get("url"):
        href = depth + item["url"]
    else:
        href = depth + f"article.html?id={item['id']}"
    img = depth + item["image"]
    return (
        '<a class="card" href="' + html_escape(href) + '">'
        '<div class="card-media">'
        '<img src="' + html_escape(img) + '" alt="' + html_escape(item["title"]) + '" loading="lazy">'
        '<span class="badge ' + CATEGORY_CLASS_MAP.get(item.get("category", ""), "cat-default") + '">' + html_escape(item["category"]) + '</span>'
        '</div>'
        '<div class="card-body">'
        '<h3 class="card-title">' + html_escape(item["title"]) + '</h3>'
        '<div class="card-meta"><time datetime="' + html_escape(item["date"]) + '">'
        + ar_format_date(item["date"]) + '</time></div>'
        '</div>'
        '</a>'
    )


def write_article_page(article: dict, related: list) -> str:
    page_dir = os.path.join(ARTICLES_DIR, str(article["id"]))
    os.makedirs(page_dir, exist_ok=True)
    page_path = os.path.join(page_dir, "index.html")
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(render_article_page(article, related))
    return page_path


def rebuild_sitemap_full(news: list) -> str:
    """يبني sitemap.xml كاملاً: الرئيسية + صفحات الناشر + الأخبار الثابتة (بلا روابط ميتة)."""
    ns = "https://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    urlset = ET.Element(f"{{{ns}}}urlset")

    def add(loc, lastmod, freq, prio):
        u = ET.SubElement(urlset, f"{{{ns}}}url")
        ET.SubElement(u, f"{{{ns}}}loc").text = loc
        ET.SubElement(u, f"{{{ns}}}lastmod").text = lastmod
        ET.SubElement(u, f"{{{ns}}}changefreq").text = freq
        ET.SubElement(u, f"{{{ns}}}priority").text = prio

    max_date = max((n.get("date", TODAY) for n in news), default=TODAY)
    add(BASE_URL, max_date, "hourly", "1.0")
    for page in SITE_PAGES:
        add(BASE_URL + page, TODAY, "monthly", "0.5")
    for n in sorted(news, key=lambda x: x.get("id", 0)):
        add(article_url(n), n.get("date", TODAY), "daily", "0.8")

    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(urlset, encoding="unicode") + "\n"
    ET.fromstring(xml)  # تحقق نهائي
    with open(SITEMAP_FILE, "w", encoding="utf-8") as f:
        f.write(xml)
    return xml


def rebuild_feed(news: list, limit: int = 20) -> str:
    """يبني feed.xml بصيغة RSS 2.0 من أحدث الأخبار."""
    import xml.dom.minidom as minidom
    items = sorted(news, key=lambda n: n.get("date", ""), reverse=True)[:limit]
    rows = []
    for n in items:
        try:
            dt = datetime.strptime(n["date"], "%Y-%m-%d").replace(
                hour=9, minute=0, tzinfo=timezone(timedelta(hours=3)))
            pub = format_datetime(dt)
        except ValueError:
            pub = format_datetime(datetime.now())
        rows.append(
            "    <item>\n"
            f"      <title>{html_escape(n['title'])}</title>\n"
            f"      <link>{html_escape(article_url(n))}</link>\n"
            f"      <guid isPermaLink=\"true\">{html_escape(article_url(n))}</guid>\n"
            f"      <pubDate>{pub}</pubDate>\n"
            f"      <category>{html_escape(n['category'])}</category>\n"
            f"      <description>{html_escape(n['excerpt'])}</description>\n"
            "    </item>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>\n'
        f"    <title>{SITE_NAME}</title>\n"
        f"    <link>{BASE_URL}</link>\n"
        f"    <description>{html_escape(SITE_DESC_SHORT)}</description>\n"
        "    <language>ar</language>\n"
        f"    <lastBuildDate>{format_datetime(datetime.now())}</lastBuildDate>\n"
        + "\n".join(rows) + "\n  </channel></rss>\n"
    )
    minidom.parseString(xml)  # تحقق صياغي
    with open(FEED_FILE, "w", encoding="utf-8") as f:
        f.write(xml)
    return xml


def backfill_mode() -> None:
    """توليد الصفحات الثابتة لكل الأخبار الحالية + تنظيف sitemap.xml + توليد feed.xml."""
    data = load_news_safely()
    news = data["news"]
    changed = 0
    for item in news:
        if not isinstance(item, dict) or "id" not in item:
            continue
        if not item.get("url"):
            item["url"] = f"news/{item['id']}/"
            changed += 1
    updated_json = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    json.loads(updated_json)  # تحقق نهائي

    if DRY_RUN:
        print(f"🟡 وضع المعاينة (DRY_RUN = True): سيُضاف حقل url إلى {changed} خبراً، "
              f"وتولد {len(news)} صفحة ثابتة داخل news/، وتُعاد كتابة sitemap.xml و feed.xml. "
              "أعد التشغيل مع DRY_RUN=false للتنفيذ الفعلي.")
        return

    create_backups()
    with open(NEWS_FILE, "w", encoding="utf-8") as f:
        f.write(updated_json)
    for item in news:
        if isinstance(item, dict) and "id" in item:
            write_article_page(item, pick_related(news, item))
    rebuild_sitemap_full(news)
    rebuild_feed(news)
    print(f"✅ تم توليد {len(news)} صفحة ثابتة داخل news/، وإعادة بناء sitemap.xml و feed.xml، "
          f"وإضافة حقل url إلى {changed} خبراً.")


def render_article_page(article: dict, related: list) -> str:
    # قالب صفحة الخبر الثابتة: نص كامل في HTML + وسوم SEO + JSON-LD
    a = article
    abs_url = article_url(a)
    abs_image = BASE_URL + a["image"]
    full_title = f"{a['title']} — {SITE_NAME}"
    depth = "../../"
    badge_class = CATEGORY_CLASS_MAP.get(a.get("category", ""), "cat-default")
    copy_script = (COPY_SCRIPT_TEMPLATE
                   .replace("__URL__", abs_url)
                   .replace("__LINK__", ICON_LINK)
                   .replace("__CHECK__", ICON_CHECK))
    paragraphs = "\n".join(
        f"      <p>{html_escape(p)}</p>" for p in a["content"]
    )
    share_links = "\n        ".join([
        f'<a class="share-btn share-fb" target="_blank" rel="noopener" aria-label="مشاركة على فيسبوك" '
        f'href="https://www.facebook.com/sharer/sharer.php?u={quote(abs_url, safe="")}">{ICON_FB}</a>',
        f'<a class="share-btn share-x" target="_blank" rel="noopener" aria-label="مشاركة على إكس (تويتر)" '
        f'href="https://twitter.com/intent/tweet?text={quote(a["title"], safe="")}&url={quote(abs_url, safe="")}">{ICON_X}</a>',
        f'<a class="share-btn share-wa" target="_blank" rel="noopener" aria-label="مشاركة على واتساب" '
        f'href="https://api.whatsapp.com/send?text={quote(a["title"] + " — " + abs_url, safe="")}">{ICON_WA}</a>',
        f'<a class="share-btn share-tg" target="_blank" rel="noopener" aria-label="مشاركة على تيليجرام" '
        f'href="https://t.me/share/url?url={quote(abs_url, safe="")}&text={quote(a["title"], safe="")}">{ICON_TG}</a>',
        f'<button class="share-btn share-copy" id="copyLink" aria-label="نسخ رابط الخبر" '
        f'title="نسخ رابط الخبر">{ICON_LINK}</button>',
    ])
    related_html = "\n".join(related_card_html(item, depth) for item in related)
    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": a["title"],
        "image": [abs_image],
        "datePublished": a["date"],
        "dateModified": a["date"],
        "articleSection": a["category"],
        "description": a["excerpt"],
        "author": [{"@type": "Person", "name": AUTHOR_NAME}],
        "publisher": {"@type": "Organization", "name": SITE_NAME},
        "mainEntityOfPage": {"@type": "WebPage", "@id": abs_url},
    }, ensure_ascii=False)

    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html_escape(full_title)}</title>
  <meta name="description" content="{html_escape(a['excerpt'])}">
  <link rel="canonical" href="{abs_url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html_escape(full_title)}">
  <meta property="og:description" content="{html_escape(a['excerpt'])}">
  <meta property="og:image" content="{abs_image}">
  <meta property="og:url" content="{abs_url}">
  <meta property="og:locale" content="ar_AR">
  <meta property="article:published_time" content="{a['date']}T09:00:00+03:00">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html_escape(full_title)}">
  <meta name="twitter:description" content="{html_escape(a['excerpt'])}">
  <meta name="twitter:image" content="{abs_image}">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⚽</text></svg>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../style.css">
  <script type="application/ld+json">
  {json_ld}
  </script>
</head>
<body>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="../../index.html">ميدان الكرة</a>
      <nav class="main-nav" id="mainNav" aria-label="أقسام الموقع">
        <a href="../../index.html">الكل</a>
        <a href="../../index.html?cat=%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1%20%D8%A7%D9%84%D9%84%D8%A7%D8%B9%D8%A8%D9%8A%D9%86">أخبار اللاعبين</a>
        <a href="../../index.html?cat=%D8%B3%D9%88%D9%82%20%D8%A7%D9%84%D8%A7%D9%86%D8%AA%D9%82%D8%A7%D9%84%D8%A7%D8%AA">سوق الانتقالات</a>
        <a href="../../index.html?cat=%D8%A7%D9%84%D8%AF%D9%88%D8%B1%D9%8A%D8%A7%D8%AA%20%D8%A7%D9%84%D8%A3%D9%88%D8%B1%D9%88%D8%A8%D9%8A%D8%A9">الدوريات الأوروبية</a>
        <a href="../../index.html?cat=%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1%20%D8%B9%D8%A7%D8%AC%D9%84%D8%A9">أخبار عاجلة</a>
      </nav>
      <button class="nav-toggle" id="navToggle" aria-label="فتح القائمة" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </header>

  <main class="container">
    <article class="article">
      <a class="breadcrumb" href="../../index.html">العودة إلى الرئيسية</a>
      <h1 class="article-title">{html_escape(a['title'])}</h1>
      <div class="article-meta">
        <span class="badge {badge_class}">{html_escape(a['category'])}</span>
        <span class="item"><time datetime="{html_escape(a['date'])}">نُشر بتاريخ {ar_format_date(a['date'])}</time></span>
      </div>
      <div class="article-image"><img src="{html_escape(depth + a['image'])}" alt="{html_escape(a['title'])}"></div>
      <div class="article-text">
{paragraphs}
      </div>
      <div class="share-row">
        <span class="share-label">شارك الخبر:</span>
        {share_links}
      </div>
    </article>

    <section>
      <div class="section-head"><h2>أخبار ذات صلة</h2></div>
      <div class="news-grid">
{related_html}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-grid">
      <div>
        <div class="footer-brand">ميدان الكرة</div>
        <p class="footer-about">منصة إخبارية متخصصة في أخبار كرة القدم العالمية: متابعة مستمرة لأخبار اللاعبين، صفقات سوق الانتقالات، ونتائج ومجريات الدوريات الأوروبية الكبرى، بمحتوى عربي سريع وموثوق.</p>
      </div>
      <div>
        <h3>أقسام الموقع</h3>
        <div class="footer-links">
          <a href="../../index.html">جميع الأخبار</a>
          <a href="../../index.html?cat=%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1%20%D8%A7%D9%84%D9%84%D8%A7%D8%B9%D8%A8%D9%8A%D9%86">أخبار اللاعبين</a>
          <a href="../../index.html?cat=%D8%B3%D9%88%D9%82%20%D8%A7%D9%84%D8%A7%D9%86%D8%AA%D9%82%D8%A7%D9%84%D8%A7%D8%AA">سوق الانتقالات</a>
          <a href="../../index.html?cat=%D8%A7%D9%84%D8%AF%D9%88%D8%B1%D9%8A%D8%A7%D8%AA%20%D8%A7%D9%84%D8%A3%D9%88%D8%B1%D9%88%D8%A8%D9%8A%D8%A9">الدوريات الأوروبية</a>
          <a href="../../index.html?cat=%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1%20%D8%B9%D8%A7%D8%AC%D9%84%D8%A9">أخبار عاجلة</a>
        </div>
      </div>
    </div>
    <div class="footer-bar">جميع الحقوق محفوظة © <span id="year">2026</span> — ميدان الكرة · <a href="../../about.html">من نحن</a> · <a href="../../editorial-policy.html">سياسة التحرير</a> · <a href="../../privacy-policy.html">سياسة الخصوصية</a> · <a href="../../contact.html">اتصل بنا</a></div>
  </footer>

  <script src="../../script.js" defer></script>
  {copy_script}</body>
</html>
'''

def create_backups() -> None:
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for path in (NEWS_FILE, SITEMAP_FILE):
        if os.path.exists(path):
            shutil.copy2(path, os.path.join(BACKUP_DIR, f"{os.path.basename(path)}.{stamp}.bak"))


def git_commit_and_push(article_id: int, title: str) -> None:
    try:
        subprocess.run(["git", "add", NEWS_FILE, SITEMAP_FILE, FEED_FILE, ARTICLES_DIR], cwd=REPO_DIR, check=True)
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
    if len(sys.argv) >= 2 and sys.argv[1] == "--backfill":
        backfill_mode()
        return
    if len(sys.argv) < 2:
        fail('الاستخدام: python publish_news.py "نص المصدر الموثوق للخبر" (أو --backfill لتوليد الصفحات الثابتة لكل الأخبار الحالية)')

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
        "url": f"news/{next_id}/",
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

    # سيعاد بناء sitemap.xml و feed.xml وصفحة الخبر الثابتة كاملة بعد حفظ news.json

    if DRY_RUN:
        print("🟡 وضع المعاينة (DRY_RUN = True) — لم يتم تعديل الملفات بعد.")
        print(json.dumps(article, ensure_ascii=False, indent=2))
        return

    create_backups()

    with open(NEWS_FILE, "w", encoding="utf-8") as f:
        f.write(updated_news_json)

    related = pick_related(updated_news, article)
    write_article_page(article, related)
    rebuild_sitemap_full(updated_news)
    rebuild_feed(updated_news)

    print(f"✅ تم تحديث news.json و sitemap.xml و feed.xml وصفحة الخبر الثابتة news/{next_id}/ بنجاح للخبر رقم #{next_id}.")

    if AUTO_GIT_PUSH:
        git_commit_and_push(next_id, article["title"])


if __name__ == "__main__":
    main()
