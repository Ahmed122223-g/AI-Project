# Truth Table & Entailment Calculator (Project #03 - Team of 6)

آلة حاسبة للمنطق (Propositional Logic) تشمل:
- Parser للجمل المنطقية (`NOT`, `AND`, `OR`, `IMPLIES`, `IFF`).
- توليد جدول الحقيقة الكامل + تصنيف الجملة (`Valid` / `Satisfiable` / `Unsatisfiable`).
- فحص الاستنتاج (`KB |= alpha`) والتكافؤ المنطقي.
- تحويل خطوة بخطوة إلى **CNF** + إثبات بالـ **Resolution**.
- مثال **Wumpus World** جاهز للتحقق من استنتاجات المحاضرة.
- واجهة رسومية `Tkinter` + رسم `matplotlib` لمقارنة زمن Truth Table مع Resolution.

## التشغيل
```powershell
python main.py        # الواجهة الرسومية
python main.py --cli  # اختبار الـ Console وحفظ رسم المقارنة
```
