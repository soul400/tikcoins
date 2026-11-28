# الملف الفني والتنفيذي الشامل لتسليم المشروع إلى فريق التطوير
# MASTER HANDOVER & TECHNICAL SPECIFICATION REPORT
## مشروع: GLOBAL FX INTELLIGENCE & CRASH MONITOR
**تاريخ وموعد التسليم:** 2026-11-18  
**الحالة التشغيلية الحالية:** النموذج الأولي (Prototype) يعمل بنجاح على `http://localhost:8000`

---

## 1. الملخص التنفيذي ونطاق المشروع (Executive Summary)

يهدف مشروع **Global FX Intelligence & Crash Monitor** إلى بناء منصة رادار مالي واستخباراتي تعمل على مدار الساعة (24/7)، لمراقبة أسعار جميع العملات الوطنية والسيادية في العالم مقابل الدولار الأمريكي ($USD$) كعملة مرجعية موحدة، مع الالتزام التام بفصل **سعر الصرف الرسمي (Official Rate)** عن **سعر الصرف الموازي أو غير الرسمي (Parallel / Informal Rate)**.

### المبادئ التأسيسية الصارمة للمنظومة:
1. **النزاهة الإحصائية المطلقة:** لا اختراع لأي أسعار وهمية ولا استخدام لبيانات تجريبية (Mock Data) في بيئة الإنتاج.
2. **الشفافية في غياب البيانات:** أي دولة لا تتوفر لها بيانات موثوقة وقابلة للتحقق ومصرح بها قانونياً، تُسجل برمجياً بحالة **`Unavailable`** بعدد مصادر `0`.
3. **قاعدة التحقق المزدوج:** يستحيل برمجياً تصنيف أي سوق موازي بـ **`VERIFIED`** أو إعلان انهيار نقدي بمستوى **`CRITICAL` (المستوى 5)** اعتماداً على مصدر موازي فردي واحد.
4. **المعمارية الهجينة الذكية:** محرك رياضي حاسوبي صارم وفوري لرصد النسب والانهيارات في أجزاء من الثانية، مدعوماً بـ **غرفة عمليات وكلاء ذكاء اصطناعي (AI Agents Room)** للتحليل الاقتصادي ومسح مستودعات GitHub تلقائياً دون دمج أي كود غير مراجع بشرياً.

---

## 2. ما تم بناؤه وتشغيله حياً في النظام الحالي (Current Built State)

المنظومة مبنية بالكامل في مجلد العمل وتعمل حياً عبر خادم FastAPI مدمج مع واجهة مستخدم مظلمة (Dark Terminal):

```mermaid
flowchart TD
    subgraph DataCollectors[طبقة جمع البيانات المستقلة]
        A1[Frankfurter ECB - 31 عملة رئيسية]
        A2[ExchangeRate-API - 162 عملة وطنية]
        B1[Bluelytics - الأرجنتين Dólar Blue]
        B2[DolarApi - الأرجنتين وفنزويلا]
        B3[elTOQUE - كوبا TRMI]
        B4[Monierate - نيجيريا Parallel]
    end

    subgraph CoreEngine[محرك المعالجة والتحليل]
        C1[Currency Normalizer: 1 USD = X Local]
        C2[Multi-Tier Crash Detector: 1h..30d]
        C3[Spread & Velocity Monitor: +5% pt / 24h]
        C4[Risk Classifier: Levels 0 to 5]
        C5[Verification: Redenomination & Stale Filter]
    end

    subgraph AgentsLayer[غرفة عمليات وكلاء الذكاء الاصطناعي]
        D1[MacroAnalystAgent: كتابة مذكرات الأزمات]
        D2[GithubScoutAgent: مسح مستودعات GitHub API]
        D3[AgentOrchestrator: التنسيق وحفظ التقارير]
    end

    subgraph InterfaceLayer[طبقة العرض والتنبيهات]
        E1[Dashboard RTL: http://localhost:8000]
        E2[Telegram Dispatcher: قوالب التنبيهات ونظام التبريد]
        E3[FastAPI REST API: Endpoints متكاملة]
    end

    DataCollectors --> CoreEngine
    CoreEngine --> InterfaceLayer
    CoreEngine --> AgentsLayer
    AgentsLayer --> InterfaceLayer
```

### المكونات المبرمجة والمجربة:
1. **محرك التوحيد القياسي (`src/normalizer/engine.py`):**
   * توحيد كافة الأسعار بصيغة: $1 \text{ USD} = X \text{ Local Currency Units}$.
   * تحويل التسعير غير المباشر (مثل $1 \text{ EUR} = 1.08 \text{ USD} \implies 0.9259 \text{ EUR}$).
   * معادلات الانخفاض (Depreciation %)، التحسن (Appreciation %)، الفجوة النقدية (Spread %)، واتساع الفجوة (Spread Expansion).
2. **محرك اكتشاف الانهيارات والشذوذ (`src/engine/`):**
   * نوافذ التراجع المالي: (1h: 1%، 3h: 2%، 6h: 3%، 24h: 5%، 7d: 10%، 30d: 15%).
   * مراقبة سرعة اتساع الفجوة النقدية (تنبيه عند تسارع $\ge +5\%$ نقاط مئوية خلال 24 ساعة).
   * تصنيف المخاطر المعتمد من 0 إلى 5 (`Level 0: NORMAL` إلى `Level 5: CRITICAL`).
   * كشف حالات حذف الأصفار (Redenomination) بنسب مضاعفات 1000 لمنع الإنذارات الكاذبة.
   * فلترة البيانات القديمة التي تجاوز عمرها 48 ساعة.
3. **غرفة عمليات وكلاء الذكاء الاصطناعي (`src/agents/`):**
   * **`MacroAnalystAgent`:** تحليل أسباب انهيار العملة، فحص التضخم والديون والاحتياطي، وصياغة مذكرات استخباراتية فورية.
   * **`GithubScoutAgent`:** وكيل OSINT يقوم دورياً أو عند الطلب بمسح GitHub Search API للبحث عن أحدث المشاريع والمستودعات والـ Scrapers المفتوحة للمصادر الموازية.
4. **لوحة التحكم التفاعلية (`static/index.html`):**
   * تعمل مباشرة على `http://localhost:8000` بتصميم عربي RTL مالي احترافي.
   * تعرض مصفوفة العملات، رادار الفجوات، سجل التنبيهات، وغرفة تقارير الوكلاء مع زر للمسح المباشر لـ GitHub، وجدول حالة المزودين.
5. **نظام تيليجرام (`src/telegram/`):**
   * قوالب التنبيهات الأربعة مكتملة باللغتين العربية والإنجليزية.
   * نظام تبريد ومنع تكرار الرسائل (Cooldown لمدة 60 دقيقة ما لم يتصاعد الخطر).
   * أوامر البوت الأساسية مسجلة.

---

## 3. نتائج تدقيق الواقع الصارمة (AUDIT Summary)

بناءً على وثيقة التدقيق **[AUDIT.md](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/AUDIT.md)**، تم حصر الفجوات بين النموذج الحالي والمواصفات الكاملة لتكون خطة عمل لفريق التطوير:

| المكون | الوضع الحالي المنجز | النواقص المطلوبة للتطوير (Gaps) |
| :--- | :--- | :--- |
| **قاعدة البيانات** | تعمل بـ `SQLite` (9 جداول) | التحويل إلى `PostgreSQL`، وإضافة الجداول الـ 4 المفقودة: `exchange_rate_snapshots`, `fx_anomalies`, `alert_settings`, `data_quality_logs`. |
| **أوامر تيليجرام** | 4 أوامر مطبقة (`/start`, `/status`, `/global`, `/spread`) + أمر الوكلاء | بناء الـ 12 أمراً المتبقية: (`/crashes`, `/top10`, `/official`, `/parallel`, `/country`, `/currency`, `/history`, `/sources`, `/health`, `/settings`, `/pause`, `/resume`). |
| **استقلالية الجدولة** | جدولة مجمعة (Official Collector واحد و Parallel واحد) | فصل الجدولة بحيث يمتلك كل مزود وظيفة وجدول استدعاء خاص به وفق قدرة الـ API وعمر النشر. |
| **ربط النوافذ بالتردد** | نوافذ الساعات (1h, 3h, 6h) تعمل على كل المصادر | تعطيل نوافذ الساعات للعملات التي لا تحدث إلا يومياً، وعرض حالة "بيانات غير كافية". |
| **الأمان وقائمة المستخدمين** | لا توجد مصادقة على الداشبورد، وبوت تيليجرام مفتوح | إضافة نظام مصادقة (Authentication)، وقائمة بيضاء لمستخدمي تيليجرام المصرح لهم (Whitelist). |

---

## 4. نتائج التقرير البحثي المدقق ومصفوفة التغطية (Research & Coverage)

بناءً على وثيقة **[RESEARCH_REPORT.md](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/RESEARCH_REPORT.md)** وملف **[coverage_matrix.csv](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/coverage_matrix.csv)**:

### أ. الإحصائيات المشتقة آلياً:
* **إجمالي الكيانات النقدية المسجلة:** **126 كياناً نقدياً** (تمثل أكثر من 165 دولة وإقليماً).
* **حالة الأسعار الرسمية (Official Status):**
  * `Available`: 124 كياناً عبر خلاصات البنك المركزي الأوروبي (Frankfurter) وخلاصة ExchangeRate-API المفتوحة.
  * `Unavailable`: كيانان فقط (كوريا الشمالية `KPW` والصومال `SOS`).
* **حالة الأسواق الموازية (Parallel Status):**
  * `Available`: **3 دول فقط عالمياً** تمتلك واجهات API مفتوحة وموثقة ومستمرة:
    1. الأرجنتين (`ARS` عبر Bluelytics و DolarApi - تصنيف `VERIFIED`).
    2. فنزويلا (`VES` عبر DolarApi Venezuela - تصنيف `MEDIUM`).
    3. كوبا (`CUP` عبر elTOQUE TRMI - تصنيف `MEDIUM`).
  * `Partial`: **دولتان فقط**:
    1. باكستان (`PKR` عبر جمعية شركات الصرافة ECAP - نشرات يومية دون REST API تلقائي).
    2. نيجيريا (`NGN` عبر Monierate - تجربة 7 أيام فقط ثم يتطلب اشتراكاً تجارياً مدفوعاً).
  * `Unavailable`: **121 كياناً نقدياً** لعدم وجود واجهات برمجية عامة وموثقة وقانونية.

### ب. جدول مزودي البيانات المعتمدين والموثقين:
1. **Frankfurter API (European Central Bank):**
   * الرابط: [https://frankfurter.dev/](https://frankfurter.dev/) | ترخيص MIT | مجاني 100% | تحديث يومي بعد 16:00 CET | 31 عملة رئيسية تشمل اليورو (بعد انضمام بلغاريا 2026/1/1)، الإسترليني، الين، والشيكل الإسرائيلي `ILS`.
2. **ExchangeRate-API (Open Endpoint):**
   * الرابط: [https://open.er-api.com/v6/latest/USD](https://open.er-api.com/v6/latest/USD) | مجاني | تحديث يومي | حظر 20 دقيقة عند السحب الجائر | يشترط Caching.
3. **Bluelytics (الأرجنتين):**
   * الرابط: [https://api.bluelytics.com.ar/v2/latest](https://api.bluelytics.com.ar/v2/latest) | مجاني مفتوح | تحديث كل 5 دقائق.
4. **DolarApi (الأرجنتين وفنزويلا):**
   * الرابط: [https://dolarapi.com/](https://dolarapi.com/) و [https://ve.dolarapi.com/v1/dolares](https://ve.dolarapi.com/v1/dolares) | ترخيص MIT.
5. **elTOQUE (كوبا):**
   * الرابط: [https://api.eltoque.com/v1/tasa](https://api.eltoque.com/v1/tasa) | يتطلب Token مجاني | حد 1 طلب/ثانية مع الإسناد الأدبي.

---

## 5. خطة عمل المرحلة القادمة لفريق التطوير (Development Action Plan)

تتوزع المهام الهندسية القادمة على 4 محاور رئيسية مرتبة بالأولوية:

### المحور الأول: ترحيل قاعدة البيانات وإكمال الجداول الـ 13 (Database Migration)
1. تشغيل حاوية PostgreSQL عبر `docker-compose.yml`.
2. تحديث `src/database/models.py` لإضافة الجداول الـ 4 المتبقية:
   * `exchange_rate_snapshots`: لحفظ اللقطات الدورية السريعة لتقليل الحمل على السلاسل التاريخية.
   * `fx_anomalies`: لتسجيل حالات الشذوذ الرياضي بشكل مستقل عن التنبيهات المرسلة.
   * `alert_settings`: جدول مستقل لإعدادات المشتركين ومستويات الحساسية ونوافذ الإشعار.
   * `data_quality_logs`: لتسجيل أخطاء المزودين، والاستجابات الفاسدة، وانقطاعات الشبكة مع الطوابع الزمنية.

### المحور الثاني: ضبط محرك الكشف وتردد المزودين (Frequency-Aware Detection)
1. تعديل `CrashDetector`: عند فحص عملة يستقيها النظام من مزود يحدث يومياً فقط (مثل معظم العملات النامية في ExchangeRate-API)، يتم تعطيل نوافذ 1h و 3h و 6h وتعيين نتيجتها كـ `"بيانات غير كافية - المصدر يومي"`.
2. تفعيل الجدولة المستقلة في APScheduler: لكل مزود Job خاص به بمعزل عن المزودين الآخرين.
3. التأكد من فصل حقل `published_at` (تاريخ صدور النشرة من المصدر) عن `recorded_at` (لحظة استلام السيرفر للطلب).

### المحور الثالث: إكمال منظومة تيليجرام والأمن (Telegram & Security)
1. إكمال الدوال البرمجية للأوامر الـ 12 المتبقية في `src/telegram/bot.py`.
2. تفعيل قائمة المستخدمين المصرح لهم (Authorized Chat IDs Whitelist) في ملف `.env`.
3. تفعيل وظيفة تنقية السجلات (Log Sanitization) لمنع تسرب الـ Tokens والمفاتيح البرمجية عند حدوث Exceptions.

### المحور الرابع: تطوير لوحة التحكم التفاعلية (Dashboard Enhancements)
1. إضافة مكتبة الرسوم البيانية التفاعلية (Recharts / Chart.js) لعرض السلاسل التاريخية الرسمية والموازية ومؤشر الفجوة.
2. بناء صفحة **Country Intelligence** لكل دولة تعرض تفاصيلها المالية ومصادرها ومستوى المخاطر وتاريخ تحركاتها.
3. بناء صفحة **Data Sources Health** التي ترصد زمن الاستجابة، ونسبة النجاح، وعدد الأخطاء لكل مزود بيانات.

---

## 6. دليل التشغيل السريع للمطورين (Developer Quickstart)

### التشغيل المحلي (Local Python):
```bash
# 1. تثبيت الحزم
pip install -r requirements.txt

# 2. تشغيل السيرفر المحلي
python src/runner.py

# 3. الوصول للوحة التحكم
# http://localhost:8000
```

### تشغيل الاختبارات (Test Suite):
```bash
# تشغيل جميع الاختبارات والتأكد من اجتيازها
python -m pytest tests/ -v
```

### التشغيل عبر Docker Compose:
```bash
# تشغيل الحاويات (PostgreSQL + Monitor App)
docker-compose up --build -d
```

---

## 7. روابط الملفات المرجعية في بيئة العمل:
* وثيقة التدقيق الكاملة: **[AUDIT.md](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/AUDIT.md)**
* التقرير البحثي الميداني: **[RESEARCH_REPORT.md](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/RESEARCH_REPORT.md)**
* مصفوفة التغطية الشاملة: **[coverage_matrix.csv](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/coverage_matrix.csv)**
* ملف المتغيرات البيئية: **[.env.example](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/.env.example)**
* لوحة التحكم الحالية: **[index.html](file:///c:/Users/soulm/Desktop/tiktok-coins-watcher/static/index.html)**
