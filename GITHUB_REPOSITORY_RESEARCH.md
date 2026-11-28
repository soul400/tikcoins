# تقرير الأبحاث الهندسية لمستودعات GitHub والتقنيات مفتوحة المصدر
# GITHUB REPOSITORY & OPEN-SOURCE RESEARCH REPORT
**المشروع:** GLOBAL FX INTELLIGENCE & CRASH MONITOR  
**تاريخ التوثيق:** 2026-11-20

---

## 1. ملخص التقييم والاعتماد (Evaluation Summary)

في إطار تفويض التطوير الشامل، تم إجراء فحص معمق لمستودعات GitHub المرشحة والمستكشفة لتسريع بناء المنظومة وضمان الجودة المؤسسية.

| المستودع / المكتبة | الرابط | الترخيص | القرار | مبرر القرار ونطاق الاستخدام |
| :--- | :--- | :--- | :---: | :--- |
| **annexare/Countries** | [GitHub Link](https://github.com/annexare/Countries) | MIT | **معتمد (Adopted)** | مرجع شامل لبيانات 250 دولة وإقليم ببيانات نقودها وعواصمها وقاراتها، تم دمجه في سجل التأسيس المرجعي الشامل P1. |
| **datasets/country-codes** | [GitHub Link](https://github.com/datasets/country-codes) | PDDL | **معتمد (Adopted)** | مطابقة أكواد ISO 3166-1 الرسمية (alpha-2, alpha-3, numeric) لمنع أي تشابه أو تكرار في السجل. |
| **datasets/currency-codes** | [GitHub Link](https://github.com/datasets/currency-codes) | PDDL | **معتمد (Adopted)** | المرجع المعياري لرموز ISO 4217 للعملات والكسور العشرية (minor units) وتواريخ العملات التاريخية. |
| **fawazahmed0/exchange-api** | [GitHub Link](https://github.com/fawazahmed0/exchange-api) | MIT | **معتمد كمرجع إضافي (Adopted with Caveat)** | مصدر بيانات يومية تاريخية بديلة، مع التأكيد الصارم على أنه ليس مصدراً لحظياً أو موازياً ولا يُعتد به في كشف الانهيارات اللحظية. |
| **apache/echarts** | [GitHub Link](https://github.com/apache/echarts) | Apache 2.0 | **معتمد (Adopted)** | محرك الرسوم البيانية الرئيسي؛ يتفوق في كثافة البيانات العالية، ومخططات الشموع والمساحة، وعرض الكرة الأرضية التفاعلية 3D ومخططات الفجوات النقدية. |
| **hustcc/echarts-for-react** | [GitHub Link](https://github.com/hustcc/echarts-for-react) | MIT | **معتمد (Adopted)** | غلاف خفيف الوزن وسلس للربط بين دورة حياة React ومحرك ECharts مع الحفاظ على الأداء وسرعة الاستجابة. |
| **TanStack/table (v8)** | [GitHub Link](https://github.com/TanStack/table) | MIT | **معتمد (Adopted)** | محرك جداول خالي من الرسوميات (Headless Grid Engine) للتحكم الدقيق في فرز وبحث وفلترة وتقسيم صفحات مصفوفة العملات. |
| **react-simple-maps** | [GitHub Link](https://github.com/zcreativelabs/react-simple-maps) | MIT | **معتمد (Adopted)** | رسم خريطة المخاطر الجغرافية ونقاط الأزمات النقدية الساخنة بدقة وتوافق تام مع التصميم المظلم المعتمد. |
| **enzonotario/dolarapi.com** | [GitHub Link](https://github.com/enzonotario/dolarapi.com) | MIT | **معتمد (Adopted)** | مزود بيانات الأسواق الموازية المستقر للأرجنتين وفنزويلا، يتم استدعاؤه كمحول رسمي وموازي في آن واحد. |
| **pyDolarVenezuela** | [GitHub Link](https://github.com/fede-mendoza/dolar-blue) | MIT | **مرجع استرشادي (Evaluated/Reference)** | تم فحص طرق استخراج أسعار فنزويلا للاستفادة منها دون دمج كود غير مدقق. |
| **Bonbast Scraping Repos** | متفرقة على GitHub | غير محدد | **مرفوض (Rejected)** | محظور برمجياً لكون موقع Bonbast محمي بواسطة Cloudflare، وأي كشط غير مصرح به ينتهك إرشادات الأمان والامتثال. |

---

## 2. معايير القبول والرفض (Adoption & Rejection Criteria)
1. **الترخيص القانوني:** رفض أي كود لا يملك ترخيصاً مفتوحاً واضحاً (MIT, Apache 2.0, BSD).
2. **الحفاظ على المعمارية الهجينة:** لا يتم استبدال محرك FastAPI الخلفي، بل يتم تكامل الواجهات الجديدة معه عبر عقود API موثقة وثابتة.
3. **أمان البيانات:** لا يتم استيراد أي مستودع يتطلب صلاحيات مفرطة أو يتصل بسيرفرات خارجية مجهولة.
