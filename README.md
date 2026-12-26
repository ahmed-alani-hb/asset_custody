# Asset Custody

تطبيق لـ ERPNext v15 يسمح بإدخال أصول الذمم بدون إيصال استلام أو فاتورة شراء.

## ماذا يفعل

يضيف خيار **Purchase Document Optional** إلى Asset Category. عند تفعيله، في أصول هذه الفئة فقط:

- يبقى حقلا Purchase Receipt و Purchase Invoice ظاهرين لكنهما غير إلزاميين.
- يمكن ربط أكثر من أصل بنفس المستند حتى لو كانت كل كميته مرتبطة بأصول أخرى. يرفض ERPNext ذلك منذ v15.125.0.

بقية الفئات تعمل كما في ERPNext الأصلي.

## المتطلبات

- Frappe v15
- ERPNext v15.125.0 أو أحدث، ضمن v15

## التثبيت

```bash
bench get-app https://github.com/ahmed-alani-hb/asset_custody
bench --site <site> install-app asset_custody
```

عند التثبيت يُفعَّل الخيار تلقائياً لفئة «ذمة» إن وُجدت. لفئات أخرى فعّله من Asset Category، ثم أعد تحميل الصفحة.

إذا كان على الموقع Client Script باسم `Asset - Custody without purchase doc` فعطّله، لأنه يفعّل Is Existing Asset ويخفي الحقلين.

## حدود

إذا كان Enable Capital Work in Progress Accounting مفعّلاً في الفئة، يبقى ERPNext يطلب مستند الشراء عند الحفظ.

## الاختبارات

```bash
bench --site <site> run-tests --app asset_custody
```
