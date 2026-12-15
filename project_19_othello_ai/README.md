# Othello (Reversi) AI with Evolved Strategy (Project #19 - Team of 6)

مشروع **Othello (Reversi) AI** كامل لمتطلبات **تيم 6 أشخاص** (المحاضرات 4 و 6)، مكتوب بأسلوب Python بسيط وواضح وسهل الشرح في المناقشة.

## المتطلبات التي يغطيها المشروع
- منطق لعبة **Othello 8x8** كامل من الصفر (`game.py`):
  - إيجاد الحركات القانونية (`valid moves`)
  - قلب القطع في الاتجاهات الثمانية (`flipping`)
  - التخطي التلقائي (`pass`) عند عدم وجود حركات
  - إنهاء اللعبة وحساب الفائز
- دالة تقييم موزونة (`ai.py`):
  - عدد القطع (`piece count`)
  - الزوايا (`corners`)
  - الحرية في الحركة (`mobility`)
  - المصفوفة الموضعية (`positional matrix`)
  - الحواف (`edges`)
- خوارزميتا **Minimax** و **Alpha-Beta Pruning** مع تحديد العمق وقياس عدد العُقد والـ Cutoffs والزمن.
- **Genetic Algorithm** لتحسين أوزان التقييم + مقارنة مع **Hill Climbing**.
- بطولة Round-Robin بين الاستراتيجيات الثلاث (`Hand-Tuned` vs `GA Evolved` vs `Hill Climbing`).
- واجهة رسومية (`Tkinter`) تعرض الحركات المتاحة (نقاط صفراء)، وتدعم اللعب ضد الذكاء الاصطناعي أو AI vs AI.
- رسم بياني (`matplotlib`) يوضح تطور الـ Fitness ونتائج البطولة (`othello_comparison.png`).

## هيكل الملفات
```text
project_19_othello_ai/
├── main.py          # نقطة التشغيل (GUI / CLI)
├── game.py          # منطق لعبة Othello 8x8
├── ai.py            # دالة التقييم + Minimax + Alpha-Beta
├── optimizer.py     # Genetic Algorithm + Hill Climbing
├── comparison.py    # مقارنة الخوارزميات والبطولة ورسوم matplotlib
├── gui.py           # الواجهة الرسومية التفاعلية (Tkinter)
└── README.md
```

## طريقة التشغيل
1. تشغيل الواجهة الرسومية (GUI):
   ```bash
   python main.py
   ```
2. تشغيل وضع الـ Console (مقارنة + تحسين + حفظ الرسم البياني):
   ```bash
   python main.py --cli
   ```
   مع خيارات اختيارية:
   ```bash
   python main.py --cli --depth 2 --pop 8 --gens 6
   ```

## توزيع الشغل المقترح على 6 أشخاص
1. **الطالب 1:** `game.py` (منطق الرقعة، الحركات القانونية، القلب، الـ pass والنهاية).
2. **الطالب 2:** دالة التقييم الموزونة والمصفوفة الموضعية في `ai.py`.
3. **الطالب 3:** `Minimax` و `Alpha-Beta Pruning` وترتيب الحركات في `ai.py`.
4. **الطالب 4:** `Genetic Algorithm` في `optimizer.py`.
5. **الطالب 5:** `Hill Climbing` + `comparison.py` (البطولة ورسوم `matplotlib`).
6. **الطالب 6:** `gui.py` (الواجهة الرسومية التفاعلية وعرض الحركات المتاحة).
