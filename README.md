# Atlas AI Studio · 33 Course Projects

مكتبة ويب محلية فيها ٣٣ مشروع ذكاء اصطناعي. كل مشروع له رابط، والواجهة بتشغّل خوارزميات Python من مجلدات المشاريع عن طريق FastAPI. احتفظ بالمستودع كامل لأن الواجهات والسيرفر مشتركين بين المشاريع.

## التشغيل على جهازك

استخدم Python 3.10 أو أحدث. من مجلد AI نفّذ أمر التثبيت مرة واحدة، وبعدها شغّل الموقع.

```powershell
python -m pip install -r requirements.txt
python -B web_start.py
```

على ويندوز تقدر تفتح **Atlas.bat** بعد التثبيت. هيفتح [المكتبة](http://127.0.0.1:8800/) في المتصفح. سيب نافذة السيرفر مفتوحة طول الاستخدام واضغط Ctrl+C لإيقافه. لتشغيل السيرفر فقط استخدم `python -B portal.py`.

- لتشغيل مشروع معين افتح مجلده ونفّذ `python main.py` في أي مشروع من الـ٣٢. لو السيرفر شغال هيفتح صفحة المشروع عليه. مشروع ١٢ متاح من [Iris Acres](http://127.0.0.1:8800/lab/12/) أو بشكل مستقل عبر `python app.py` داخل مجلده.
- اختار **شرح وتجربة بالعربي** داخل المشروع عشان تجرّب مثال جاهز. في المحاكاة استخدم شريط الخطوات والسرعة. في الألعاب اضغط على مكان متاح، واستخدم **Undo** للتراجع عن دور. تغييرات إعدادات الخصم بتتطبّق مع مباراة جديدة.
- التجارب بتعرض آخر ست نتائج في الصفحة، و**Export CSV** بينزّل الجدول الحالي عند الطلب. المفضلة بتتحفظ محليًا في المتصفح. إعادة تحميل الصفحة بتمسح المقارنات وبتبدأ مباراة جديدة.
- نسبة التصويت في KNN هي نسبة الجيران اللي اختاروا الفئة. تجارب القروض والقواعد الطبية والرسائل للتعليم فقط. استخدم بيانات افتراضية.
- واجهة الويب بتغطي التجارب التفاعلية الرئيسية. احتفظنا بالكود الأصلي وأوامر `--cli` للتجارب الإضافية والتقارير القديمة. بعض طرق البحث ليها حدود تشغيل، منها ٤٠ ألف حالة في لغز البلاطات و٨ محطات للبحث الشامل في التوصيل.

## التطوير والاختبار

ملف `catalog.py` فيه إعدادات التجارب، و`engines.py` بيحمّل وحدات كل مشروع، و`labs.py` و`boards.py` بيربطوا المحركات بالواجهة في `studio/`. شغّل `python -B -m unittest test_portal` من المجلد الرئيسي لاختبار الصفحات والتجارب والألعاب. السيرفر متصمم لجهاز محلي بعملية واحدة، وبيحتفظ بحالات اللعب مؤقتًا في الذاكرة.

## قائمة المشاريع الـ 33

| # | المشروع | المجلد | المحاضرات |
|---:|---|---|---|
| 1 | Search Algorithms Tracer | [project_01_search_algorithms_tracer](./project_01_search_algorithms_tracer) | Lec 2, Lec 3 |
| 2 | Minimax & Alpha-Beta Tree Tracer | [project_02_minimax_tree_tracer](./project_02_minimax_tree_tracer) | Lec 4 |
| 3 | Truth Table & Entailment Calculator | [project_03_truth_table_calculator](./project_03_truth_table_calculator) | Lec 7 |
| 4 | Hill Climbing Function Optimizer | [project_04_hill_climbing_optimizer](./project_04_hill_climbing_optimizer) | Lec 6 |
| 5 | KNN House Price Estimator | [project_05_knn_house_price](./project_05_knn_house_price) | Lec 8 |
| 6 | Vacuum Cleaner Robot Agent | [project_06_vacuum_cleaner_agent](./project_06_vacuum_cleaner_agent) | Lec 2, Lec 3 |
| 7 | Water Jug Problem Solver | [project_07_water_jug_solver](./project_07_water_jug_solver) | Lec 2 |
| 8 | River Crossing Puzzle Solver | [project_08_river_crossing_solver](./project_08_river_crossing_solver) | Lec 2 |
| 9 | Tic-Tac-Toe AI | [project_09_tic_tac_toe_ai](./project_09_tic_tac_toe_ai) | Lec 4 |
| 10 | Nim Game AI | [project_10_nim_game_ai](./project_10_nim_game_ai) | Lec 4 |
| 11 | Genetic String Evolver | [project_11_genetic_string_evolver](./project_11_genetic_string_evolver) | Lec 6 |
| 12 | KNN Flower Classifier | [project_12_knn_flower_classifier](./project_12_knn_flower_classifier) | Lec 8 |
| 13 | Family Relations Reasoner | [project_13_family_relations_reasoner](./project_13_family_relations_reasoner) | Lec 7 |
| 14 | Maze Pathfinding Visualizer | [project_14_maze_pathfinding](./project_14_maze_pathfinding) | Lec 2, Lec 3 |
| 15 | 8-Puzzle & 15-Puzzle Solver | [project_15_eight_puzzle_solver](./project_15_eight_puzzle_solver) | Lec 2, Lec 3 |
| 16 | Egypt Route Planner | [project_16_egypt_route_planner](./project_16_egypt_route_planner) | Lec 2, Lec 3 |
| 17 | Connect-Four AI | [project_17_connect_four_ai](./project_17_connect_four_ai) | Lec 4 |
| 18 | Tic-Tac-Toe Agent That Learns | [project_18_tic_tac_toe_learning](./project_18_tic_tac_toe_learning) | Lec 4, Lec 8 |
| 19 | Othello (Reversi) AI with Evolved Strategy | [project_19_othello_ai](./project_19_othello_ai) | Lec 4, Lec 6 |
| 20 | N-Queens Local Search Lab | [project_20_n_queens_lab](./project_20_n_queens_lab) | Lec 6 |
| 21 | Delivery Route Optimizer | [project_21_delivery_route_optimizer](./project_21_delivery_route_optimizer) | Lec 3, Lec 6 |
| 22 | Wumpus World Agent | [project_22_wumpus_world_agent](./project_22_wumpus_world_agent) | Lec 2, Lec 3, Lec 7 |
| 23 | Logic Puzzle Solver (Knights & Knaves) | [project_23_knights_knaves_solver](./project_23_knights_knaves_solver) | Lec 7 |
| 24 | Medical Diagnosis Expert System | [project_24_medical_diagnosis_expert](./project_24_medical_diagnosis_expert) | Lec 7, Lec 8 |
| 25 | Student Performance Predictor | [project_25_student_performance](./project_25_student_performance) | Lec 8 |
| 26 | Loan Approval Advisor | [project_26_loan_approval_advisor](./project_26_loan_approval_advisor) | Lec 6, Lec 7, Lec 8 |
| 27 | Warehouse Box-Pushing Puzzle Solver | [project_27_warehouse_sokoban](./project_27_warehouse_sokoban) | Lec 2, Lec 3 |
| 28 | Escape the Labyrinth (Player vs Guards) | [project_28_escape_labyrinth](./project_28_escape_labyrinth) | Lec 3, Lec 4, Lec 6 |
| 29 | University Timetable Generator | [project_29_timetable_generator](./project_29_timetable_generator) | Lec 6 |
| 30 | Mancala (Kalah) AI | [project_30_mancala_ai](./project_30_mancala_ai) | Lec 2, Lec 4, Lec 6 |
| 31 | Snake AI Agent | [project_31_snake_ai_agent](./project_31_snake_ai_agent) | Lec 2, Lec 3, Lec 6 |
| 32 | Smart Trip Budget Planner | [project_32_smart_trip_planner](./project_32_smart_trip_planner) | Lec 2, Lec 3, Lec 6, Lec 8 |
| 33 | Spam Filter: Rules vs. Learning | [project_33_spam_filter](./project_33_spam_filter) | Lec 7, Lec 8 |
