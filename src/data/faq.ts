/** FAQ — general questions for /faq/. Service-specific questions live in services.ts. */
import type { L } from '../i18n';

export interface FaqGroup {
  title: L;
  items: { q: L; a: L }[];
}

export const FAQ: FaqGroup[] = [
  {
    title: { en: 'Before you book', ar: 'قبل الحجز' },
    items: [
      {
        q: { en: 'Is Termitech licensed by Dubai Municipality?', ar: 'هل تيرميتك مرخّصة من بلدية دبي؟' },
        a: {
          en: 'Yes. Dubai Municipality licenses us for general pest control and for termite control, which needs its own approval. The municipality publishes its list of licensed companies, and you can check any company by calling 800 900. Technicians should also carry a municipality ID card, so feel free to ask for it.',
          ar: 'نعم، فنحن مرخّصون من بلدية دبي لمكافحة الحشرات عموماً ولمكافحة النمل الأبيض التي تتطلب موافقة خاصة. تنشر البلدية قائمة بالشركات المرخّصة، ويمكنك التحقق من أي شركة بالاتصال على 800900. كما يجب أن يحمل الفنيون بطاقة صادرة عن البلدية، ويحق لك أن تطلب الاطلاع عليها.',
        },
      },
      {
        q: { en: 'How can I tell if I have termites?', ar: 'كيف أعرف إن كان لديّ نمل أبيض؟' },
        a: {
          en: 'Look for mud tubes on walls or skirting, wood that sounds hollow when tapped, bubbling paint, and discarded wings near windows and doors. If you find any of these, leave them as they are and book an inspection, because they help us trace where the termites are coming from.',
          ar: 'ابحث عن أنابيب طينية على الجدران أو الحواف السفلية، أو خشب يُصدر صوتاً أجوف عند النقر عليه، أو طلاء منتفخ، أو أجنحة متساقطة قرب النوافذ والأبواب. إن وجدت أياً منها فاتركه كما هو واحجز معاينة، لأنه يساعدنا على تتبّع مصدر النمل الأبيض.',
        },
      },
      {
        q: { en: 'Who arranges pest control in a rented home, the landlord or the tenant?', ar: 'من يتولى مكافحة الحشرات في المسكن المستأجر، المالك أم المستأجر؟' },
        a: {
          en: 'Check your tenancy contract first. In Dubai the landlord is responsible for maintenance unless the contract says otherwise, and many contracts do. We work with landlords, tenants and property managers.',
          ar: 'راجع عقد الإيجار أولاً. ففي دبي يتحمل المالك أعمال الصيانة ما لم ينص العقد على خلاف ذلك، وهو أمر شائع في العقود. ونحن نعمل مع الملاك والمستأجرين وشركات إدارة العقارات.',
        },
      },
    ],
  },
  {
    title: { en: 'Booking and visits', ar: 'الحجز والزيارات' },
    items: [
      {
        q: { en: 'How do I get a quote?', ar: 'كيف أحصل على عرض سعر؟' },
        a: {
          en: 'Message us on WhatsApp, call 04 229 4647 or use the form on our contact page. We will arrange an inspection at a time that suits you, then send your quote.',
          ar: 'راسلنا عبر واتساب، أو اتصل على 04 229 4647، أو استخدم النموذج في صفحة التواصل. سنرتب معاينة في الوقت الذي يناسبك، ثم نرسل إليك عرض السعر.',
        },
      },
      {
        q: { en: 'Do you inspect before quoting?', ar: 'هل تجرون معاينة قبل تقديم عرض السعر؟' },
        a: {
          en: 'Usually, yes. An inspection lets us recommend the right treatment and give you an accurate quote.',
          ar: 'نعم في الغالب، فالمعاينة تتيح لنا التوصية بالمعالجة المناسبة وتقديم عرض سعر دقيق.',
        },
      },
      {
        q: { en: 'Which areas do you cover?', ar: 'ما المناطق التي تغطونها؟' },
        a: {
          en: 'We are licensed in Dubai, Abu Dhabi and Sharjah, and work with homes and businesses across the UAE.',
          ar: 'نحن مرخّصون في دبي وأبوظبي والشارقة، ونخدم المنازل والمنشآت في مختلف أنحاء الإمارات.',
        },
      },
    ],
  },
  {
    title: { en: 'Safety', ar: 'السلامة' },
    items: [
      {
        q: { en: 'Are treatments safe for children and pets?', ar: 'هل المعالجات آمنة للأطفال والحيوانات الأليفة؟' },
        a: {
          en: 'We use municipality-approved products and apply them to the required safety standards. Your technician will tell you how long to keep children and pets out of treated areas.',
          ar: 'نستخدم منتجات معتمدة من البلدية ونطبّقها وفق معايير السلامة المطلوبة، وسيخبرك الفني بالمدة التي يجب فيها إبعاد الأطفال والحيوانات الأليفة عن المناطق المعالَجة.',
        },
      },
      {
        q: { en: 'Do I need to leave my home?', ar: 'هل يلزمني مغادرة المنزل؟' },
        a: {
          en: 'It depends on the treatment. Gel treatment causes little disruption, while spraying and fogging mean staying out of treated areas for a period your technician will confirm.',
          ar: 'يعتمد ذلك على نوع المعالجة، فالطُّعم الهلامي لا يكاد يسبب إزعاجاً، بينما يتطلب الرش والرش الضبابي الابتعاد عن المناطق المعالَجة لفترة يحددها الفني.',
        },
      },
      {
        q: { en: 'Are there alternatives to spraying?', ar: 'هل توجد بدائل للرش؟' },
        a: {
          en: 'Yes. We use gel bait for cockroaches and ants, and bait stations can be added for termites. Your technician will recommend the right option after the inspection.',
          ar: 'نعم، نستخدم الطُّعم الهلامي للصراصير والنمل، ويمكن إضافة محطات الطُّعوم لمكافحة النمل الأبيض، ويوصي الفني بالخيار الأنسب بعد المعاينة.',
        },
      },
    ],
  },
  {
    title: { en: 'Quotes and contracts', ar: 'عروض الأسعار والعقود' },
    items: [
      {
        q: { en: 'How much does pest control cost?', ar: 'كم تبلغ تكلفة مكافحة الحشرات؟' },
        a: {
          en: 'It depends on the size of the property, the pest and the treatment needed. Ask for a quote on WhatsApp or through our contact form; we usually prepare it after a short inspection.',
          ar: 'تعتمد التكلفة على مساحة العقار ونوع الحشرة والمعالجة المطلوبة. اطلب عرض سعر عبر واتساب أو من خلال نموذج التواصل، ونُعدّه عادةً بعد معاينة قصيرة.',
        },
      },
      {
        q: { en: 'Do you offer service contracts?', ar: 'هل تقدمون عقود خدمة؟' },
        a: {
          en: 'Yes. Besides one-off treatments, we run scheduled programmes for homes and businesses that need regular visits.',
          ar: 'نعم، فإلى جانب المعالجات لمرة واحدة، نقدّم برامج مجدولة للمنازل والمنشآت التي تحتاج إلى زيارات منتظمة.',
        },
      },
      {
        q: { en: 'Do you issue warranty certificates?', ar: 'هل تصدرون شهادات ضمان؟' },
        a: {
          en: 'Yes. We issue a warranty certificate for pre-construction termite treatment.',
          ar: 'نعم، نُصدر شهادة ضمان لمعالجة النمل الأبيض قبل البناء.',
        },
      },
    ],
  },
  {
    title: { en: 'Contractors and developers', ar: 'المقاولون والمطورون' },
    items: [
      {
        q: { en: 'Can you register as an approved vendor?', ar: 'هل يمكنكم التسجيل ضمن قائمة المورّدين المعتمدين لدينا؟' },
        a: {
          en: 'Yes. We can register on your approved vendor list and work on standard credit terms.',
          ar: 'نعم، يمكننا التسجيل ضمن قائمة المورّدين المعتمدين لديكم، والعمل وفق شروط الائتمان المعتادة.',
        },
      },
      {
        q: { en: 'Can you work to our construction schedule?', ar: 'هل يمكنكم العمل وفق الجدول الزمني لمشروعنا؟' },
        a: {
          en: 'Yes. Pre-construction treatment is applied at each soil stage, so we plan visits around your excavation, backfill and slab dates.',
          ar: 'نعم، تُطبَّق معالجة ما قبل البناء في كل مرحلة من مراحل التربة، لذا نخطط زياراتنا وفق مواعيد الحفر والردم وصب البلاطة لديكم.',
        },
      },
    ],
  },
];
