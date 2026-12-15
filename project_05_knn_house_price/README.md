# KNN House Price Estimator (Project #05 - Team of 6)

مشروع **تقدير أسعار الشقق باستخدام KNN** (محاضرة 8)، مصمم لتيم 6 طلاب بأسلوب Python بسيط وواضح وسهل الشرح في المناقشة.

## المتطلبات التي يغطيها المشروع
- بيانات شقق مدمجة (`data/houses.csv`) بأكثر من 200 صف (`area`, `rooms`, `location_score`, `age`, `price`) تعمل **Offline** بالكامل.
- تنظيف البيانات (حذف التكرار، معالجة القيم الفارغة بالوسيط، إزالة القيم الشاذة) مع خيار تشغيل/إيقاف.
- تطبيع البيانات (`Min-Max Normalization`) مع خيار تشغيل/إيقاف.
- تنفيذ **KNN Regression & Classification من الصفر (From Scratch)** ومقارنته مع `scikit-learn` عند توفرها.
- تصنيف الشقة إلى: `cheap` / `medium` / `expensive` مع حساب الـ `Accuracy` و `Confusion Matrix`.
- مقارنة مسافة **Euclidean** مع **Manhattan**.
- تجربة **Overfitting (`K=1`)** مقابل **Underfitting (`K` كبير)** وحفظ رسم `overfitting_curve.png`.
- واجهة رسومية (`Tkinter`) تعرض السعر المتوقع والفئة وجدول **أقرب K شقق مشابهة**.

## هيكل الملفات
```text
project_05_knn_house_price/
├── main.py            # نقطة التشغيل (GUI / CLI)
├── data_loader.py     # تحميل وتنظيف وتطبيع وتقسيم البيانات
├── knn_models.py      # KNN من الصفر + غلاف scikit-learn + المقاييس
├── experiments.py     # جداول المقارنة ورسوم matplotlib
├── gui.py             # الواجهة الرسومية (Tkinter)
└── data/
    └── houses.csv     # بيانات الشقق (>200 صف)
```

## طريقة التشغيل
1. تشغيل الواجهة الرسومية (GUI):
   ```bash
   python main.py
   ```
2. تشغيل وضع الـ Console (مع جدول المقارنة وحفظ الرسومات):
   ```bash
   python main.py --cli
   ```

## توزيع الشغل المقترح على 6 أشخاص
1. **الطالب 1:** `data/houses.csv` + `data_loader.py` (التحميل والتنظيف والتطبيع).
2. **الطالب 2:** `euclidean_distance` و `manhattan_distance` و `find_k_nearest` في `knn_models.py`.
3. **الطالب 3:** KNN Regression من الصفر + مقاييس `MAE/RMSE/R2`.
4. **الطالب 4:** KNN Classification من الصفر + `Confusion Matrix` ومقارنة `scikit-learn`.
5. **الطالب 5:** `experiments.py` (رسم الـ Overfitting/Underfitting وجدول المقارنة).
6. **الطالب 6:** `gui.py` (الواجهة الرسومية وعرض أقرب K شقق).
