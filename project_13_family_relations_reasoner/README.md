# Family Relations Reasoner (Project #13 - Team of 6)

مشروع **مُستنتِج العلاقات العائلية (Family Relations Reasoner)** يغطي **المحاضرة 7 (Propositional / First-Order Horn Logic & Resolution)**، ومكتوب بلغة Python بسيطة وواضحة من الصفر (**from scratch**).

## المميزات الأساسية
- ملف بيانات عائلة جاهز (`data/sample_family.txt`) يحتوي على أكثر من **70 حقيقة عائلية** عبر 4 أجيال.
- قواعد **Horn Rules** كاملة للعلاقات:
  - `parent`, `grandfather`, `grandmother`, `great_grandfather`
  - `sibling`, `brother`, `sister`
  - `paternal_uncle`, `maternal_uncle`, `paternal_aunt`, `maternal_aunt`
  - `cousin`, `father_in_law`, `mother_in_law`, `brother_in_law`, `sister_in_law`, `in_law`, `ancestor`
- استنتاج بطريقة **Forward Chaining** و **Backward Chaining** مع عرض **سلسلة الاستدلال (Inference Chain)**.
- إضافة أو حذف الحقائق مباشرة من الواجهة الرسومية مع **إعادة الاستنتاج الفوري**.
- **اكتشاف التناقضات (Contradiction Detection)** باستخدام خوارزمية **Resolution** (مثل: أن يكون شخص أباً لنفسه، أو ذكراً وأنثى في نفس الوقت، أو وجود دورة في النسب).
- واجهة رسومية (`Tkinter`) ترسم **شجرة العائلة** وتوفر صندوق استعلام تفاعلي.
- رسم بياني (`matplotlib`) يقارن زمن التشغيل مقابل حجم العائلة (`runtime_benchmark.png`).

## هيكل الملفات
```text
project_13_family_relations_reasoner/
├── main.py              # نقطة التشغيل (GUI / CLI / Benchmark)
├── facts_kb.py          # قراءة/حفظ/توليد الحقائق وإدارة قاعدة المعرفة
├── rules.py             # قواعد Horn + Forward Chaining + Backward Chaining
├── contradiction.py     # كشف التناقضات باستخدام Resolution (CNF)
├── comparison.py        # جدول المقارنة ورسم زمن التشغيل مقابل حجم العائلة
├── gui.py               # الواجهة الرسومية التفاعلية (Tkinter)
└── data/
    └── sample_family.txt
```

## طريقة التشغيل
1. تشغيل الواجهة الرسومية:
   ```bash
   python main.py
   ```
2. تشغيل وضع الـ Console وطباعة الاستنتاجات وجدول المقارنة:
   ```bash
   python main.py --cli
   ```
3. توليد الرسم البياني لزمن التشغيل فقط:
   ```bash
   python main.py --benchmark
   ```

## توزيع العمل على فريق من 6 أشخاص
1. **الطالب 1:** `facts_kb.py` + إعداد ملف `data/sample_family.txt`.
2. **الطالب 2:** تصميم قواعد `HORN_RULES` + `Forward Chaining` في `rules.py`.
3. **الطالب 3:** `Backward Chaining` وعرض سلسلة الإثبات في `rules.py`.
4. **الطالب 4:** `contradiction.py` (بناء عبارات CNF وخوارزمية Resolution).
5. **الطالب 5:** `gui.py` (رسم شجرة العائلة + الاستعلام + إضافة/حذف الحقائق).
6. **الطالب 6:** `comparison.py` + `main.py` + الاختبار والتوثيق.
