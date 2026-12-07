# طراحی نمودار ER — سامانه جامع شرکت هواپیمایی و فرودگاه

پروژه درس طراحی پایگاه داده‌ها، دانشگاه اصفهان (استاد: دکتر تابع‌الحجه)

## اعضای گروه
| نام و نام خانوادگی | شماره دانشجویی |
|محمد کریمی|4023613060|
|معصومه براتی|4033623005|

## خروجی‌ها
- گزارش نهایی: [REPORT.pdf](REPORT.pdf)
- نمودارهای زیرمحیط قبل از ادغام (امتیازی):
  - [عملیات پرواز و ناوگان](diagrams/view1_flight_operations_fleet.pdf)
  - [منابع انسانی، آموزش و ایمنی](diagrams/view2_human_resources.pdf)
  - [فروش](diagrams/view3_sales.pdf)
- نمودار EER نهایی و یکپارچه: [airline_EER_full.pdf](diagrams/airline_EER_full.pdf)

![Integrated EER](diagrams/airline_EER_full.png)

## ساخت دوباره نمودارها
نیاز به Python 3 و Graphviz دارد:
```bash
cd src && python3 er_model.py ../diagrams
```
