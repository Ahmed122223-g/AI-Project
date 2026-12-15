# Delivery Route Optimizer (Project #21 - Team of 6)

تخطيط مسار التوصيل لـ **20 نقطة توصيل** داخل مدينة بها مبانٍ (عوائق):
- المرحلة 1: `A*` مقابل `UCS` لحساب مصفوفة المسافات.
- المرحلة 2: `Hill Climbing (2-swap)`, `Random-Restart`, `Genetic Algorithm`, ودعم تعدد المناديب (`Multiple Couriers`).

```powershell
python main.py        # الواجهة الرسومية
python main.py --cli  # اختبار الـ Console وحفظ الرسم البياني
```
