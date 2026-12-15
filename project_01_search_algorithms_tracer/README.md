# Search Algorithms Tracer (Project #01 - Team of 6)

مشروع **Search Algorithms Tracer** كامل لمتطلبات **تيم 6 أشخاص** (تيم 4 + 5 + 6)، مكتوب بأسلوب Python بسيط وواضح وبدون أي مكتبات خارجية (كل شيء بمكتبات Python الأساسية + `Tkinter`).

## المتطلبات التي يغطيها المشروع
- قراءة الـ Graph من ملف (`JSON`) أو **رسمه بالماوس مباشرة داخل الواجهة الرسومية** (إضافة عقد، إضافة حواف بأوزان، تحريك، حذف، تحديد Start/Goal).
- تنفيذ كل الخوارزميات **from scratch**:
  1. `BFS`
  2. `DFS`
  3. `UCS`
  4. `Greedy Best-First`
  5. `A*`
  6. `DLS` (Depth-Limited Search)
  7. `IDS` (Iterative Deepening Search)
- جدول خطوات (`Step Table`) يعرض عند كل خطوة: العقدة الموسعة، `g(n)`، `h(n)`، `f(n)`، الأبناء المضافين، `Explored Set`، ومحتوى الـ `Frontier`.
- فحص برمجي للـ Heuristic:
  - **Admissibility:** \(h(n) \le h^*(n)\)
  - **Consistency:** \(h(u) \le c(u,v) + h(v)\)
  - وتلوين العقد والحواف المخالفة باللون الأحمر داخل الـ GUI.
- تصدير جدول الخطوات إلى ملف **CSV** أو **TXT** للمذاكرة.
- جدول مقارنة كامل بين كل الخوارزميات (`Expanded Nodes`, `Path Cost`, `Optimality`, `Time`).
- 3 أمثلة جاهزة داخل `graphs/`:
  - `romania.json` (مثال رومانيا من المحاضرة)
  - `example_egypt_mini.json` (مثال إضافي من تصميم الفريق)
  - `example_heuristic_violation.json` (مثال فيه عقد وحواف تخالف Admissibility و Consistency لتجربة التحديد بالأحمر)

## طريقة التشغيل
```powershell
cd e:\Code\python\AI\search_algorithms_tracer

# تشغيل الواجهة الرسومية (GUI)
python main.py

# تشغيل وضع الـ Console على خريطة رومانيا
python main.py --cli

# تشغيل خوارزمية معينة وتصدير جدول الخطوات إلى CSV
python main.py --cli --algo "A*" --export steps_astar.csv

# اختبار مثال مخالفات الـ Heuristic
python main.py --cli --file graphs/example_heuristic_violation.json
```

## توزيع الشغل المقترح على 6 أشخاص
1. **الطالب 1:** `graph.py` + ملفات الـ JSON الثلاثة (`romania.json` والأمثلة).
2. **الطالب 2:** `BFS` + `DFS` + `UCS` في `algorithms.py`.
3. **الطالب 3:** `Greedy Best-First` + `A*` في `algorithms.py`.
4. **الطالب 4:** `DLS` + `IDS` + فحص الـ `Admissibility & Consistency` في `graph.py`.
5. **الطالب 5:** `gui.py` (رسم الـ Graph بالماوس + التنقل `Next Step` / `Prev Step` + جدول الخطوات).
6. **الطالب 6:** `tracer.py` (تنسيق جداول المقارنة + تصدير CSV/TXT).
