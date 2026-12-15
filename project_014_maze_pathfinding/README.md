# Maze Pathfinding Visualizer (Project #14 - Team of 6)

مشروع **Maze Pathfinding Visualizer** كامل لمتطلبات **تيم 6 أشخاص**، مكتوب بأسلوب Python بسيط وواضح وسهل الشرح في المناقشة.

## المتطلبات التي يغطيها المشروع (Team of 4 + 5 + 6)
- قراءة المتاهة من ملف نصي (`.txt`) أو توليدها عشوائياً.
- خلايا بتكاليف مختلفة:
  - `.` عادية = **1**
  - `M` طين (Mud) = **3**
  - `W` ماء (Water) = **5**
  - `#` جدار (مغلق)
  - `S` البداية، `E` النهاية
- تنفيذ كل الخوارزميات **from scratch**:
  1. `BFS` (Breadth-First Search)
  2. `DFS` (Depth-First Search)
  3. `UCS` (Uniform Cost Search)
  4. `IDS` (Iterative Deepening Search)
  5. `Greedy Best-First` (Manhattan)
  6. `A*` بثلاثة Heuristics:
     - `Manhattan` (Admissible & Consistent)
     - `Euclidean` (Admissible & Consistent)
     - `Non-Admissible (3x Manhattan)` (لتوضيح تأثير المبالغة في التقدير على الـ Optimality)
  7. `Bidirectional Search`
- طباعة المسار في الـ Console على شكل Grid (`*` تمثل المسار).
- واجهة رسومية (`Tkinter`) تعرض المتاهة، الخلايا المستكشفة، والمسار النهائي **خطوة بخطوة** (تلقائي أو بزر `Next Step`).
- الرسم بالماوس: إضافة/مسح الجدران، الطين، الماء، وتحريك `S` و `E`.
- جدول مقارنة كامل: `Path Length`, `Path Cost`, `Expanded Nodes`, `Time (ms)` + تحليل الـ Optimality للـ Heuristics.
- مقارنة **matplotlib** على **10 متاهات بأحجام مختلفة** (`benchmark_comparison.png`).

## هيكل الملفات
```text
maze_pathfinding/
├── main.py              # نقطة التشغيل (GUI / CLI / Benchmark)
├── maze.py              # تحميل/حفظ/توليد/طباعة المتاهة وحساب التكلفة
├── algorithms.py        # كل خوارزميات البحث from scratch
├── comparison.py        # جدول المقارنة + تحليل الـ Heuristics + رسم 10 متاهات
├── gui.py               # الواجهة الرسومية التفاعلية (Tkinter)
└── mazes/
    ├── sample_basic.txt
    ├── sample_weights.txt    # يوضح الفرق بين BFS و UCS
    └── sample_heuristic.txt  # يوضح تأثير الـ Non-Admissible Heuristic
```

## طريقة التشغيل
1. تأكد من تثبيت `matplotlib` (لرسومات المقارنة):
   ```bash
   pip install matplotlib
   ```
2. تشغيل الواجهة الرسومية (GUI):
   ```bash
   python main.py
   ```
3. تشغيل وضع الـ Console وطباعة المسارات وجدول المقارنة:
   ```bash
   python main.py --cli
   ```
   أو مع ملف معين:
   ```bash
   python main.py --cli --file mazes/sample_weights.txt
   ```
4. تشغيل المقارنة على 10 متاهات وحفظ الرسم البياني:
   ```bash
   python main.py --benchmark
   ```

## توزيع الشغل المقترح على 6 أشخاص
1. **الطالب 1:** `maze.py` + ملفات المتاهات (`sample_*.txt`) + طباعة المسار في الـ Console.
2. **الطالب 2:** `BFS` + `DFS` + `IDS` في `algorithms.py`.
3. **الطالب 3:** `UCS` + `Bidirectional Search` في `algorithms.py`.
4. **الطالب 4:** `Greedy Best-First` + `A*` بالـ 3 Heuristics وتحليل الـ Optimality.
5. **الطالب 5:** `gui.py` (رسم المتاهة + التحريك خطوة بخطوة + الرسم بالماوس).
6. **الطالب 6:** `comparison.py` (جدول المقارنة + اختبار 10 متاهات + رسومات `matplotlib`).
