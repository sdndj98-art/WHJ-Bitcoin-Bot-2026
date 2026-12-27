# WHJ — التقرير البحثي اليومي | 2026-12-28

**التوقيت المرجعي:** 01:48 بغداد

## حالة المستودع وPR

- المستودع: `sdndj98-art/WHJ-Bitcoin-Bot-2026`.
- الفرع: `research/global-evidence-strategy-lab-20261112`.
- PR #122: مفتوح، Draft، غير مدمج، و`mergeable=false`.
- الرأس الذي تم التحقق منه قبل تحديث هذا التقرير: `18442ae3a49c0fb9b7160d35bd999b326169a735`.
- Base: `main`، SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- المقارنة وقت الفحص: Diverged، 415 ahead / 1,486 behind، و89 ملفاً متغيراً.
- [PR #122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122) — لا دمج ولا rebase شامل.
- آخر تحديث للتدقيق: [Commit c0dafca](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/c0dafcae6a6775f1810ebae67524a630ec758994).

## CI المؤكد على الرأس السابق

[Termux Repository Audit #52149885044](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52149885044) على `18442ae3`:
- Python 3.13.18.
- Compilation: ناجح.
- Unit tests: **600 passed** خلال 9.319 ثانية.
- `git diff --check`: ناجح.
- Artifacts: لا يوجد.

هذا التشغيل يخص `18442ae3`، وليس تحديث التوثيق اللاحق `c0dafca`. يلزم تحقق CI على الرأس الجديد قبل اعتباره مختبراً.

## Bitcoin — 17 مرشحاً

[Run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439) و[Artifact #17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199) ما زالا متاحين وغير منتهيي الصلاحية. اسم الأرشيف `whj-multi-strategy-research-39` وبصمة GitHub `05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`.

- المصدر: Coinbase BTC-USD، 36,000 شمعة ساعة؛ OOS: 10,800 شمعة.
- ترتيب صافي OOS التاريخي 1x: RSI14 -1.36% (11 صفقة)، Bollinger -7.95% (70)، Z-Score20 -9.95% (133)، Donchian55/20 -12.10% (176)، Volume Breakout -12.32% (227)، Volatility Squeeze -12.55% (197)، RSI2 -16.30% (216)، SMA200 -16.70% (181)، ROC60 -17.14% (215)، ROC120 -18.18% (198)، ATR Channel -19.18% (307)، Donchian20/10 -19.85% (339)، ROC20 -19.86% (319)، SMA20/50 -25.83% (364)، EMA12/26 -25.86% (369)، OBV -33.92% (547)، Stochastic -40.41% (695).
- جميعها سالبة عند 1x/2x/3x. RSI14 الأقل خسارة فقط، وليس رابحاً؛ 11 صفقة عينة غير كافية.
- هذه إشارات Long/Flat وليست 17 نظام دخول/خروج مستقلاً مكتملاً. فترة OOS كُشفت سابقاً ولا تمثل Holdout نهائياً محمياً.

**القرار: 0/17 مؤهلة.** لا نتيجة Backtest جديدة على الرأس الحالي.

## Slow Momentum

تمت مراجعة [Workflow](../.github/workflows/slow-momentum-isolated-research.yml) و[التقرير التاريخي](WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md). التشغيل يدوي أو Push بمسارات محددة، ولا يوجد Schedule. أحدث تقرير مفصل هو Run #32: 56 يوم -2.0545% (15 صفقة)، 84 يوم -7.2307% (7)، 112 يوم -11.0823% (13)، مع تكاليف 2x/3x أسوأ. PBO=0.40 محصور بثلاثة مرشحين فقط. Artifact Run #32 لم يظهر في قائمة الأرشيفات الحالية؛ هذه أرقام من التقرير التاريخي وليست إعادة حساب من ZIP حديث.

## الذهب

[Run #21](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450) و[Artifact #17334083065](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450/artifacts/17334083065) متاحان وغير منتهيي الصلاحية؛ الاسم `whj-gc-f-gold-21` وبصمة الأرشيف `07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`.

- البيانات GC=F اليومية من Yahoo، وليست XAUUSD Spot.
- EMA50/EMA200 + ATR90: 20 صفقة في الأقسام الثلاثة بحسب التقرير الحالي، ولم تتفوق على Buy & Hold في جميع الأقسام.
- لا توجد بيانات تاريخية موثقة من Exness Bid/Ask مع مواصفات العقد والجلسات والعمولة والـSwap؛ لذلك لا يوجد تقييم Spot صالح.

## التغييرات والمخاطر

- تم تحديث [سجل التدقيق adversarial audit](WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md) بإضافة مطابقة رأس PR الحالي، نتيجة CI، حالة الأرشيفات، وتحديد الفجوات.
- لم يتغير أي كود تداول أو اختبار أو دفتر أو رصيد أو حد مخاطرة أو Schedule.
- لم يُنفذ Backtest جديد، ولم يُطلق workflow dispatch؛ لا توجد أداة dispatch مؤكدة في اتصال GitHub الحالي.
- PR ما زال يتضمن مسارات تشغيلية حساسة: `.github/workflows/btc-10usd-paper.yml` و`.github/workflows/deploy-dashboard-pages.yml` و`btc_paper_runner.py` و`dual_portfolio.json`. يجب عزلها ومراجعتها قبل أي دمج.

## الخطوة التالية

1. تشغيل العامل البحثي المعزول المرتبط بـ[Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) على بيانات Coinbase مجمدة، مع state machines كاملة وملفات صفقات/Equity قابلة لإعادة الإنتاج.
2. اختبار Coinbase وBitstamp على نافذة UTC متطابقة وحفظ Holdout لم يُستخدم في الاختيار.
3. عدم إضافة نموذج spread/depth اصطناعي؛ انتظر بيانات quotes/depth مؤرخة.
4. إبقاء XAUUSD متوقفاً حتى توفير ملف وسيط موثق.
5. إبقاء PR #122 مفتوحاً وDraft وغير مدمج حتى مراجعة تباعد الفروع والمسارات التشغيلية.

**السلامة:** بحث تاريخي وورقي فقط؛ لا أوامر حقيقية، لا أسرار، لا Telegram، لا تغيير محافظ أو دفاتر أو مخاطر أو جداول، لا reset/seed، لا deploy ولا merge.
