# Minimax & Alpha-Beta Tree Tracer (Project #02 - Team of 6)

مشروع **Minimax & Alpha-Beta Tree Tracer** (المحاضرة الرابعة) مكتوب بأسلوب Python بسيط وواضح وسهل الشرح في المناقشة.

## المتطلبات التي يغطيها المشروع
- قراءة شجرة اللعب من ملف `JSON` أو توليد شجرة عشوائية (بالـ `depth` والـ `branching factor`).
- تنفيذ خوارزميتي **Minimax** و **Alpha-Beta Pruning** **from scratch** مع تتبع قيم `alpha` و `beta` والفروع المقطوعة (Pruned Branches).
- اختبار **Move Ordering** (الأصلية vs أفضل ترتيب Best-Case vs أسوأ ترتيب Worst-Case).
- واجهة رسومية (`Tkinter`) ترسم الشجرة وتلوّن العقد والفروع المقطوعة **خطوة بخطوة** (Next / Prev / Auto Play).
- وضع **Quiz Mode** لاختبار الطالب بإدخال قيم العقد الداخلية وتصحيحها تلقائياً.
- جدول مقارنة + رسم بياني `matplotlib` لعدد الأوراق المقيّمة مقابل العمق (`Minimax` مقابل `Alpha-Beta` بالترتيب العشوائي والأمثل).
- 3 ملفات `JSON` جاهزة لأمثلة المحاضرة داخل مجلد `trees/`.

## هيكل الملفات
```text
project_02_minimax_tree_tracer/
├── main.py              # نقطة التشغيل (GUI / CLI / Benchmark)
├── tree_model.py        # تحميل وتوليد الشجرة وترتيب الفروع وحساب أماكن الرسم
├── algorithms.py        # Minimax و Alpha-Beta from scratch مع سجل الخطوات
├── comparison.py        # جدول المقارنة + رسم matplotlib
├── gui.py               # واجهة Tkinter التفاعلية + وضع Quiz
└── trees/
    ├── sample_lecture_classic.json
    ├── sample_pruning_showcase.json
    └── sample_depth4_binary.json
```

## طريقة التشغيل
```bash
# فتح الواجهة الرسومية
python main.py

# تشغيل العرض في الـ Console وجدول المقارنة
python main.py --cli
python main.py --cli --file trees/sample_pruning_showcase.json

# إنشاء رسم المقارنة البياني (benchmark_minimax.png)
python main.py --benchmark
```

## توزيع الشغل المقترح على 6 أشخاص
1. **الطالب 1:** `tree_model.py` (تحميل `JSON` وتوليد الأشجار العشوائية) + ملفات `trees/*.json`.
2. **الطالب 2:** خوارزمية `Minimax` مع سجل الخطوات في `algorithms.py`.
3. **الطالب 3:** خوارزمية `Alpha-Beta` وحساب `alpha`/`beta` والـ Pruning في `algorithms.py`.
4. **الطالب 4:** ميزة `Move Ordering` (best vs worst) ووضع `Quiz Mode`.
5. **الطالب 5:** `gui.py` (رسم الشجرة والتحريك خطوة بخطوة وتلوين الفروع المقطوعة).
6. **الطالب 6:** `comparison.py` (جدول المقارنة ورسم `matplotlib`).
