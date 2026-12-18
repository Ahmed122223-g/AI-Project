# KNN Flower Classifier — Project #12 (Team of 6)

مشروع تصنيف الأزهار (`Iris`) وبيانات (`Wine`) باستخدام خوارزمية **K-Nearest Neighbors (KNN)** مبنية بالكامل **from scratch** ومقارنة مع `scikit-learn`، مع فصل تام بين **كود الذكاء الاصطناعي المخصص للمناقشة** و**الواجهة الرسومية الاحترافية**.

---

## هيكلة الملفات (فصل الكود عن الواجهة)

| الملف | الوظيفة |
|---|---|
| `knn_engine.py` | **الكود الأساسي للمناقشة** (بدون أي كود GUI): تحميل البيانات واستكشافها، تقسيم Train/Test، حساب Z-Score Normalization، حساب المسافات (Euclidean / Manhattan)، التنبؤ خطوة بخطوة، حساب الدقة ومصفوفة الارتباك، ومقارنة `Scratch` مع `scikit-learn`. |
| `main.py` | **تشغيل مشروع الـ Console للمناقشة:** يعرض كل الخطوات بالتفصيل + الجداول + تتبع تنبؤ زهرة خطوة بخطوة + حفظ الرسومات البيانية. |
| `gui.py` | **الواجهة الرسومية التفاعلية المستقلة (`Tkinter` + `matplotlib`)**: 3 تبويبات احترافية (التنبؤ المباشر بالرسم والتتبع، مقارنة النماذج ومصفوفة الارتباك، مختبر Overfitting/Underfitting). |

---

## طريقة التشغيل

```powershell
cd e:\Code\python\AI\project_12_knn_flower_classifier

# 1. تشغيل مشروع الكود (للمناقشة في الـ Console وحفظ الرسومات)
python main.py

# 2. تشغيل الواجهة الرسومية المستقلة (GUI)
python gui.py
# أو:
python main.py --gui
```

---

## خطوات الكود الأساسية للمناقشة (`knn_engine.py`)

1. **تحميل واستكشاف البيانات (`load_dataset`, `explore_dataset`):** قراءة `Iris` (150 عينة، 4 ميزات، 3 أصناف) و `Wine` (178 عينة، 13 ميزة، 3 أصناف).
2. **تقسيم البيانات (`stratified_train_test_split`):** تقسيم 75% تدريب و25% اختبار مع الحفاظ على نسبة كل صنف.
3. **توحيد المقياس (`fit_standardizer`, `transform_standardizer`):** تطبيق `Z-score = (x - mean) / std` باستخدام إحصائيات التدريب فقط لتجنب Data Leakage.
4. **حساب المسافة (`euclidean_distance`, `manhattan_distance`):** مقارنة مسافة L2 و L1.
5. **التنبؤ خطوة بخطوة (`knn_predict_detailed`):** حساب المسافات، ترتيب أقرب `K` جيران، التصويت بالأغلبية، وحساب نسبة الثقة.
6. **التقييم (`compute_accuracy`, `compute_confusion_matrix`):** قياس الدقة ومصفوفة الارتباك ومطابقتها مع `scikit-learn`.
7. **تحليل `Overfitting` و `Underfitting`:** إثبات أن `K=1` يحفظ بيانات التدريب (100% Train) بينما `K` الكبيرة تسبب Underfitting.
