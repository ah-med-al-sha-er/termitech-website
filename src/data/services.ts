/**
 * SERVICES — content for /services/ and each /services/<slug>/ page, in English and Arabic.
 * Source: Termitech 2025 presentation (treatment methods) and 2025 company profile.
 * No prices are published on the website: every enquiry leads to a quote.
 * `method` holds the steps of a treatment; it is left empty where the page explains the work another way
 * (termite control has its own before/after-construction sections; cleaning is arranged through partners).
 */
import type { L } from '../i18n';
import type { IconName } from '../components/icons';
import type { SpecimenName } from './specimens';

export type Audience = 'home' | 'business' | 'construction';

export interface Step {
  title: L;
  text: L;
}

export interface Service {
  slug: string;
  icon: IconName;
  specimen?: SpecimenName;
  /** Related Pest Guide entries */
  pests: string[];
  audiences: Audience[];
  name: L;
  short: L;
  intro: L;
  /** Meta description, when the intro does not open with the service itself */
  meta?: L;
  /** Search-result title, when people search for the pests rather than the service name */
  metaName?: L;
  method: Step[];
  prep: L<string[]>;
  safety?: L;
  faq?: { q: L; a: L }[];
}

export const SERVICES: Service[] = [
  {
    slug: 'termite-control',
    icon: 'termite',
    specimen: 'termite',
    pests: ['termites'],
    audiences: ['home', 'business', 'construction'],
    name: { en: 'Termite control', ar: 'مكافحة النمل الأبيض' },
    short: {
      en: 'Soil treatment for new buildings and drill-and-inject treatment for existing ones.',
      ar: 'معالجة التربة للمباني الجديدة، والمعالجة بالثقب والحقن للمباني القائمة.',
    },
    intro: {
      en: 'Termites live in colonies in the soil and feed on the timber in buildings. We treat the soil while a building goes up, and reach the colony beneath buildings that are already standing.',
      ar: 'يعيش النمل الأبيض، ويُعرف أيضاً بالرمة، في مستعمرات داخل التربة، ويتغذى على أخشاب المباني. نعالج التربة أثناء إنشاء المبنى، ونصل إلى المستعمرة أسفل المباني القائمة.',
    },
    meta: {
      en: 'Termite control in Dubai, Abu Dhabi and Sharjah: soil treatment for new buildings and drill-and-inject treatment for existing ones.',
      ar: 'مكافحة النمل الأبيض (الرمة) في دبي وأبوظبي والشارقة: معالجة التربة للمباني الجديدة، والمعالجة بالثقب والحقن للمباني القائمة.',
    },
    method: [],
    prep: {
      en: [
        'Clear access to cupboards, affected walls and skirting',
        'Tell us about any pipes or cables under the floor',
        'Keep children and pets away while we work',
      ],
      ar: [
        'أتِح الوصول إلى الخزائن والجدران المصابة وحوافها السفلية',
        'أخبرنا بأي أنابيب أو كابلات تحت الأرضية',
        'أبعد الأطفال والحيوانات الأليفة أثناء العمل',
      ],
    },
    faq: [
      {
        q: { en: 'Do I need radar detection?', ar: 'هل أحتاج إلى الكشف بالرادار؟' },
        a: {
          en: 'Not always. Radar detection is optional and helps confirm activity inside walls. Your technician will advise after the inspection.',
          ar: 'ليس دائماً. الكشف بالرادار اختياري، ويساعد على تأكيد النشاط داخل الجدران، وسينصحك الفني بشأنه بعد المعاينة.',
        },
      },
      {
        q: { en: 'Why treat the soil before building?', ar: 'لماذا تُعالَج التربة قبل البناء؟' },
        a: {
          en: 'Treating each layer of soil before the slab is poured leaves a continuous treated zone under and around the building. That is much harder to achieve once the building is finished.',
          ar: 'معالجة كل طبقة من التربة قبل صب البلاطة تترك نطاقاً معالَجاً متصلاً أسفل المبنى وحوله، وهذا يصعب تحقيقه بعد اكتمال البناء.',
        },
      },
    ],
  },
  {
    slug: 'general-pest-control',
    icon: 'cockroach',
    specimen: 'cockroach',
    pests: ['cockroaches', 'ants'],
    audiences: ['home', 'business'],
    name: { en: 'General pest control', ar: 'مكافحة الحشرات العامة' },
    short: {
      en: 'Spray and gel bait for cockroaches and ants.',
      ar: 'الرش والطُّعم الهلامي لمكافحة الصراصير والنمل.',
    },
    intro: {
      en: 'We spray common areas and place gel bait in the cracks, cupboards and kitchen spaces where cockroaches and ants hide.',
      ar: 'نرشّ المساحات المشتركة، ونضع الطُّعم الهلامي في الشقوق والخزائن وأركان المطبخ التي تختبئ فيها الصراصير والنمل.',
    },
    metaName: { en: 'Cockroach and ant control', ar: 'مكافحة الصراصير والنمل' },
    meta: {
      en: 'Cockroach and ant control for homes and businesses in Dubai, Abu Dhabi and Sharjah, using spray and gel bait. Request a quote.',
      ar: 'مكافحة الصراصير والنمل في المنازل والمنشآت في دبي وأبوظبي والشارقة، بالرش والطُّعم الهلامي. اطلب عرض سعر.',
    },
    method: [
      {
        title: { en: 'Inspect', ar: 'المعاينة' },
        text: {
          en: 'We identify the species, where they shelter and how they get in.',
          ar: 'نحدد نوع الحشرة وأماكن اختبائها ومنافذ دخولها.',
        },
      },
      {
        title: { en: 'Spray', ar: 'الرش' },
        text: {
          en: 'We spray common areas such as reception areas, washrooms and dining halls.',
          ar: 'نرشّ المساحات المشتركة كالاستقبال ودورات المياه وصالات الطعام.',
        },
      },
      {
        title: { en: 'Gel bait', ar: 'الطُّعم الهلامي' },
        text: {
          en: 'We apply gel along skirting, inside cupboards and in kitchen crevices, where cockroaches shelter.',
          ar: 'نضع الطُّعم الهلامي على امتداد الحواف السفلية للجدران وداخل الخزائن وفي شقوق المطبخ، حيث تحتمي الصراصير.',
        },
      },
      {
        title: { en: 'Follow up', ar: 'المتابعة' },
        text: {
          en: 'We advise on hygiene and sealing entry points, and come back if activity continues.',
          ar: 'ننصحك بإجراءات النظافة وسد المنافذ، ونعود إذا استمر النشاط.',
        },
      },
    ],
    prep: {
      en: [
        'Empty kitchen cupboards and store food away',
        'Clean before the visit, then leave treated areas unwashed until we advise',
        'Keep children and pets out until surfaces are dry',
      ],
      ar: [
        'أفرغ خزائن المطبخ واحفظ الطعام بعيداً',
        'نظّف قبل الزيارة، ولا تغسل المناطق المعالَجة حتى نخبرك',
        'أبعد الأطفال والحيوانات الأليفة حتى تجف الأسطح',
      ],
    },
    faq: [
      {
        q: { en: 'Why do I still see cockroaches after treatment?', ar: 'لماذا ما زلت أرى صراصير بعد المعالجة؟' },
        a: {
          en: 'Some activity in the first few days is normal, because gel bait works through the population gradually. If it continues, let us know and we will come back.',
          ar: 'من الطبيعي رؤية بعضها في الأيام الأولى، لأن الطُّعم الهلامي يقضي عليها تدريجياً. وإذا استمر النشاط فأخبرنا لنعود.',
        },
      },
    ],
  },
  {
    slug: 'bed-bug-treatment',
    icon: 'bedbug',
    specimen: 'bed-bug',
    pests: ['bed-bugs'],
    audiences: ['home', 'business'],
    name: { en: 'Bed bug treatment', ar: 'مكافحة بق الفراش' },
    short: {
      en: 'Direct spraying of beds, furniture and the cracks where bed bugs hide.',
      ar: 'رش مباشر للأسرّة والأثاث والشقوق التي يختبئ فيها بق الفراش.',
    },
    intro: {
      en: 'Bed bugs hide in mattress seams, bed frames and cracks close to where people sleep. We treat each hiding place directly, with low-odour products that do not stain.',
      ar: 'يختبئ بق الفراش في دروز المراتب وهياكل الأسرّة والشقوق القريبة من أماكن النوم. نعالج كل مخبأ مباشرة بمنتجات قليلة الرائحة لا تترك بقعاً.',
    },
    meta: {
      en: 'Bed bug treatment in Dubai, Abu Dhabi and Sharjah. We spray mattresses, furniture and cracks directly with low-odour products that do not stain.',
      ar: 'مكافحة بق الفراش في دبي وأبوظبي والشارقة. نرشّ المراتب والأثاث والشقوق مباشرة بمنتجات قليلة الرائحة لا تترك بقعاً.',
    },
    method: [
      {
        title: { en: 'Inspect', ar: 'المعاينة' },
        text: {
          en: 'We check mattresses, bed frames, headboards and sofas to see how far the infestation has spread.',
          ar: 'نفحص المراتب وهياكل الأسرّة وألواح الرأس والأرائك لتحديد مدى انتشار الإصابة.',
        },
      },
      {
        title: { en: 'Treat', ar: 'المعالجة' },
        text: {
          en: 'We spray every hiding place directly, so the product reaches the bugs where they rest.',
          ar: 'نرشّ كل مخبأ مباشرة ليصل المبيد إلى الحشرات حيث تستقر.',
        },
      },
      {
        title: { en: 'Follow up', ar: 'المتابعة' },
        text: {
          en: 'A follow-up treatment deals with bugs that hatch after the first visit.',
          ar: 'نعود بمعالجة متابعة للتخلص من الحشرات التي تفقس بعد الزيارة الأولى.',
        },
      },
    ],
    prep: {
      en: [
        'Hot-wash bedding and clothes, then keep them bagged',
        'Clear clutter around beds and under furniture',
        'Do not move furniture between rooms, as this spreads the bugs',
      ],
      ar: [
        'اغسل الأغطية والملابس بماء ساخن واحفظها في أكياس مغلقة',
        'أزل الأغراض المتراكمة حول الأسرّة وتحت الأثاث',
        'لا تنقل الأثاث بين الغرف، فذلك ينشر البق',
      ],
    },
    faq: [
      {
        q: { en: 'Can bed bugs be cleared in one visit?', ar: 'هل يمكن القضاء على بق الفراش في زيارة واحدة؟' },
        a: {
          en: 'Usually not. Bed bug eggs are well protected, so most cases need a follow-up treatment, which your technician will plan with you.',
          ar: 'في الغالب لا، فبيوض بق الفراش محمية جيداً، لذا تحتاج معظم الحالات إلى معالجة متابعة يخطط لها الفني معك.',
        },
      },
    ],
  },
  {
    slug: 'flying-insect-control',
    icon: 'mosquito',
    specimen: 'mosquito',
    pests: ['mosquitoes', 'flies'],
    audiences: ['home', 'business'],
    name: { en: 'Flying insect control', ar: 'مكافحة الحشرات الطائرة' },
    short: {
      en: 'Fogging and misting for flies and mosquitoes.',
      ar: 'الرش الضبابي والرذاذ لمكافحة الذباب والبعوض.',
    },
    intro: {
      en: 'We control house flies, fruit flies and mosquitoes with municipality-approved products. Treatment starts with the fly season and is repeated when needed.',
      ar: 'نكافح الذباب المنزلي وذباب الفاكهة والبعوض بمنتجات معتمدة من البلدية. تبدأ المعالجة مع بداية موسم الذباب وتتكرر عند الحاجة.',
    },
    metaName: { en: 'Mosquito and fly control', ar: 'مكافحة البعوض والذباب' },
    meta: {
      en: 'Mosquito and fly control in Dubai, Abu Dhabi and Sharjah: fogging, misting and residual spray with municipality-approved products.',
      ar: 'مكافحة البعوض والذباب في دبي وأبوظبي والشارقة بالرش الضبابي والرذاذ وبمنتجات معتمدة من البلدية.',
    },
    method: [
      {
        title: { en: 'Fog and mist', ar: 'الرش الضبابي والرذاذ' },
        text: {
          en: 'Fogging and fine misting reach open areas and the shaded spots where insects rest.',
          ar: 'يصل الرش الضبابي والرذاذ الدقيق إلى المساحات المفتوحة والأماكن المظللة التي تستقر فيها الحشرات.',
        },
      },
      {
        title: { en: 'Residual spray', ar: 'الرش ذو الأثر المتبقي' },
        text: {
          en: 'We spray the surfaces insects land on, so control lasts between visits.',
          ar: 'نرشّ الأسطح التي تحط عليها الحشرات لتستمر المكافحة بين الزيارات.',
        },
      },
      {
        title: { en: 'Fly killers', ar: 'أجهزة صعق الذباب' },
        text: {
          en: 'We inspect and service electric fly killers and other fly traps on site. New units, bulbs and glue boards can be supplied on request.',
          ar: 'نفحص أجهزة صعق الذباب الكهربائية والمصائد الأخرى في الموقع ونصونها، ويمكن توفير أجهزة ومصابيح وألواح لاصقة جديدة عند الطلب.',
        },
      },
    ],
    prep: {
      en: [
        'Close windows and doors before fogging starts',
        'Cover fish tanks and switch off aquarium pumps',
        'Stay out of treated areas for the time advised',
      ],
      ar: [
        'أغلق النوافذ والأبواب قبل بدء الرش الضبابي',
        'غطِّ أحواض الأسماك وأوقف مضخاتها',
        'ابقَ خارج المناطق المعالَجة طوال المدة المحددة',
      ],
    },
  },
  {
    slug: 'rodent-control',
    icon: 'rodent',
    specimen: 'rat',
    pests: ['rodents'],
    audiences: ['home', 'business'],
    name: { en: 'Rodent control', ar: 'مكافحة القوارض' },
    short: {
      en: 'Bait stations and traps for rats and mice, with advice on keeping them out.',
      ar: 'محطات الطُّعوم والمصائد للتخلص من الجرذان والفئران، مع إرشادات لمنع عودتها.',
    },
    intro: {
      en: 'Rats and mice contaminate food, gnaw wiring and breed quickly. We clear them with bait stations and traps.',
      ar: 'تلوّث الجرذان والفئران الطعام وتقضم الأسلاك وتتكاثر بسرعة. نتخلص منها بمحطات الطُّعوم والمصائد.',
    },
    metaName: { en: 'Rat and mouse control', ar: 'مكافحة الفئران والقوارض' },
    meta: {
      en: 'Rat and mouse control in Dubai, Abu Dhabi and Sharjah: bait stations, traps and advice on sealing the gaps they use to get in.',
      ar: 'مكافحة الفئران والجرذان في دبي وأبوظبي والشارقة بمحطات الطُّعوم والمصائد، مع إرشادات لسد منافذ دخولها.',
    },
    method: [
      {
        title: { en: 'Bait stations', ar: 'محطات الطُّعوم' },
        text: {
          en: 'We install bait stations at key points, then service and refill them on every visit.',
          ar: 'نركّب محطات الطُّعوم في المواقع الرئيسية، ونصونها ونعيد تعبئتها في كل زيارة.',
        },
      },
      {
        title: { en: 'Traps', ar: 'المصائد' },
        text: {
          en: 'Glue boards and live traps go where rodents run. We replace them as needed and remove captured rodents hygienically.',
          ar: 'نضع الألواح اللاصقة والمصائد الحية في مسارات القوارض، ونستبدلها عند الحاجة، ونزيل القوارض المصطادة بطريقة صحية.',
        },
      },
      {
        title: { en: 'Sealing entry points', ar: 'سد المنافذ' },
        text: {
          en: 'We show you which gaps to seal so rodents cannot get back in.',
          ar: 'نحدد لك الفتحات التي ينبغي سدها حتى لا تعود القوارض.',
        },
      },
    ],
    prep: {
      en: [
        'Note where you have seen droppings or gnawing',
        'Store food in sealed containers, off the floor',
        'Keep children and pets away from bait stations',
      ],
      ar: [
        'دوّن الأماكن التي لاحظت فيها فضلات أو آثار قضم',
        'احفظ الطعام في عبوات محكمة بعيداً عن الأرض',
        'أبعد الأطفال والحيوانات الأليفة عن محطات الطُّعوم',
      ],
    },
  },
  {
    slug: 'snake-lizard-control',
    icon: 'snake',
    specimen: 'snake',
    pests: ['snakes', 'lizards'],
    audiences: ['home', 'business'],
    name: { en: 'Snake and lizard control', ar: 'مكافحة الثعابين والسحالي' },
    short: {
      en: 'Repellent treatment inside the property and around its perimeter.',
      ar: 'معالجة طاردة داخل العقار وحول محيطه.',
    },
    intro: {
      en: 'We keep snakes and lizards away with a granular repellent indoors and a municipality-approved treatment around the perimeter.',
      ar: 'نُبعد الثعابين والسحالي بمادة طاردة حبيبية في الداخل، ومعالجة معتمدة من البلدية حول المحيط الخارجي.',
    },
    meta: {
      en: 'Snake and lizard control in Dubai and across the UAE: granular repellent indoors and a municipality-approved treatment around the property.',
      ar: 'مكافحة الثعابين والسحالي في دبي والإمارات بمادة طاردة حبيبية في الداخل ومعالجة معتمدة من البلدية حول العقار.',
    },
    method: [
      {
        title: { en: 'Indoors', ar: 'في الداخل' },
        text: {
          en: 'We apply a granular repellent where activity has been seen.',
          ar: 'نضع مادة طاردة حبيبية في الأماكن التي لوحظ فيها النشاط.',
        },
      },
      {
        title: { en: 'Perimeter', ar: 'المحيط الخارجي' },
        text: {
          en: 'Outside, we spread municipality-approved products whose odour keeps snakes and lizards away.',
          ar: 'ننشر في الخارج منتجات معتمدة من البلدية تُبعد رائحتها الثعابين والسحالي.',
        },
      },
      {
        title: { en: 'Advice', ar: 'الإرشاد' },
        text: {
          en: 'We point out the gaps, debris and rodent activity that attract them.',
          ar: 'ننبّهك إلى الفتحات والمخلفات ونشاط القوارض التي تجذبها.',
        },
      },
    ],
    prep: {
      en: [
        'Clear rubble, stacked materials and long grass nearby',
        'Keep children and pets indoors during outdoor work',
        'Tell us where you have seen activity',
      ],
      ar: [
        'أزل الركام والمواد المكدسة والأعشاب الطويلة القريبة',
        'أبقِ الأطفال والحيوانات الأليفة في الداخل أثناء العمل الخارجي',
        'أخبرنا بالأماكن التي لاحظت فيها نشاطاً',
      ],
    },
    safety: {
      en: 'If you see a snake, keep your distance, keep children and pets away and do not try to catch it. If someone is bitten, call 998 for an ambulance.',
      ar: 'إذا رأيت ثعباناً فابتعد عنه وأبعد الأطفال والحيوانات الأليفة، ولا تحاول الإمساك به. وفي حال التعرض للدغة، اتصل بالإسعاف على الرقم 998.',
    },
  },
  {
    slug: 'bee-wasp-removal',
    icon: 'wasp',
    specimen: 'wasp',
    pests: ['bees-wasps'],
    audiences: ['home', 'business'],
    name: { en: 'Bee and wasp removal', ar: 'إزالة أعشاش النحل والدبابير' },
    short: {
      en: 'Nest removal by technicians in full protective equipment.',
      ar: 'إزالة الأعشاش على يد فنيين بمعدات الوقاية الكاملة.',
    },
    intro: {
      en: 'A nest near a door, roof or AC unit puts people at risk of being stung. We remove accessible nests using municipality-approved methods, in full protective equipment.',
      ar: 'العش القريب من باب أو سطح أو وحدة تكييف يعرّض الناس لخطر اللسع. نزيل الأعشاش التي يمكن الوصول إليها بطرق معتمدة من البلدية وبمعدات الوقاية الكاملة.',
    },
    meta: {
      en: 'Bee and wasp nest removal in Dubai and across the UAE, by technicians in full protective equipment using municipality-approved methods.',
      ar: 'إزالة أعشاش النحل والدبابير في دبي والإمارات على يد فنيين بمعدات الوقاية الكاملة وبطرق معتمدة من البلدية.',
    },
    method: [
      {
        title: { en: 'Remove', ar: 'الإزالة' },
        text: {
          en: 'We find the nest, check that it can be reached safely, then treat and remove it.',
          ar: 'نحدد موقع العش ونتحقق من إمكانية الوصول إليه بأمان، ثم نعالجه ونزيله.',
        },
      },
      {
        title: { en: 'Prevent', ar: 'الوقاية' },
        text: {
          en: 'We advise on sealing the spot so a new nest is not built there.',
          ar: 'ننصحك بإغلاق الموضع حتى لا يُبنى فيه عش جديد.',
        },
      },
    ],
    prep: {
      en: [
        'Keep people and pets well away from the nest',
        'Note where the nest is and when activity peaks',
        'Do not spray, block or disturb the nest',
      ],
      ar: [
        'أبعد الجميع والحيوانات الأليفة عن العش',
        'دوّن موقع العش وأوقات ذروة النشاط',
        'لا ترشّ العش ولا تسدّه ولا تزعجه',
      ],
    },
    safety: {
      en: 'Disturbing a nest can set off a defensive swarm. Anyone with a known sting allergy should stay well away.',
      ar: 'قد يؤدي إزعاج العش إلى هجوم جماعي دفاعي، وعلى من يعاني حساسية معروفة من اللسع الابتعاد تماماً.',
    },
  },
  {
    slug: 'bird-control',
    icon: 'bird',
    specimen: 'pigeon',
    pests: ['pigeons'],
    audiences: ['home', 'business'],
    name: { en: 'Bird control', ar: 'مكافحة الطيور' },
    short: {
      en: 'Removing birds and keeping them off with spikes, nets or ultrasonic deterrents.',
      ar: 'إبعاد الطيور ومنع عودتها بالأشواك أو الشباك أو الأجهزة فوق الصوتية.',
    },
    intro: {
      en: 'Pigeons foul facades, balconies and AC units, and their nests block drains. We remove the birds already present and fit deterrents that suit the building.',
      ar: 'يلوّث الحمام الواجهات والشرفات ووحدات التكييف، وتسد أعشاشه المصارف. نُبعد الطيور الموجودة ونركّب وسائل الردع المناسبة للمبنى.',
    },
    metaName: { en: 'Pigeon and bird control', ar: 'مكافحة الحمام والطيور' },
    meta: {
      en: 'Pigeon and bird control in Dubai, Abu Dhabi and Sharjah. We remove birds and fit spikes, nets or ultrasonic devices to keep them off the building.',
      ar: 'مكافحة الحمام والطيور في دبي وأبوظبي والشارقة. نُبعد الطيور ونركّب الأشواك أو الشباك أو الأجهزة فوق الصوتية لمنع عودتها.',
    },
    method: [
      {
        title: { en: 'Survey', ar: 'المعاينة' },
        text: {
          en: 'We note where birds roost and nest, and how they use the building.',
          ar: 'نرصد أماكن جثوم الطيور وتعشيشها وكيفية استخدامها للمبنى.',
        },
      },
      {
        title: { en: 'Clear', ar: 'الإبعاد' },
        text: {
          en: 'We remove the birds already present, inside and outside the premises.',
          ar: 'نُبعد الطيور الموجودة من داخل المبنى وخارجه.',
        },
      },
      {
        title: { en: 'Deter', ar: 'الردع' },
        text: {
          en: 'We install spikes, nets or ultrasonic devices, depending on the site.',
          ar: 'نركّب الأشواك أو الشباك أو الأجهزة فوق الصوتية بحسب طبيعة الموقع.',
        },
      },
    ],
    prep: {
      en: [
        'Send photos of the affected areas if you can',
        'Arrange access to roofs, balconies and plant rooms',
        'Do not feed birds around the building',
      ],
      ar: [
        'أرسل صوراً للمناطق المتضررة إن أمكن',
        'رتّب الوصول إلى الأسطح والشرفات وغرف المعدات',
        'لا تُطعم الطيور حول المبنى',
      ],
    },
  },
  {
    slug: 'stray-cat-control',
    icon: 'cat',
    pests: [],
    audiences: ['business', 'home'],
    name: { en: 'Stray cat control', ar: 'مكافحة القطط الضالة' },
    short: {
      en: 'Cage traps for stray cats, installed and maintained to municipal requirements.',
      ar: 'أقفاص إمساك للقطط الضالة، تُركَّب وتُتابَع وفق متطلبات البلدية.',
    },
    intro: {
      en: 'Stray cats around bins, car parks and accommodation cause hygiene and noise problems. We install cage traps and maintain them in line with municipal requirements.',
      ar: 'تسبب القطط الضالة حول حاويات النفايات ومواقف السيارات والمساكن مشكلات في النظافة وإزعاجاً. نركّب أقفاص الإمساك ونتابعها وفق متطلبات البلدية.',
    },
    meta: {
      en: 'Stray cat control in Dubai, Abu Dhabi and Sharjah. We install and maintain cage traps in line with municipal requirements.',
      ar: 'مكافحة القطط الضالة في دبي وأبوظبي والشارقة. نركّب أقفاص الإمساك ونتابعها وفق متطلبات البلدية.',
    },
    method: [
      {
        title: { en: 'Install', ar: 'التركيب' },
        text: {
          en: 'We agree with you where the traps go, then install them.',
          ar: 'نتفق معك على أماكن الأقفاص ونركّبها.',
        },
      },
      {
        title: { en: 'Maintain', ar: 'المتابعة' },
        text: {
          en: 'We check the traps as the municipality requires, and advise on securing the waste and food that draw cats in.',
          ar: 'نتفقد الأقفاص كما تشترط البلدية، وننصحك بتأمين النفايات ومصادر الطعام التي تجذب القطط.',
        },
      },
    ],
    prep: {
      en: ['Tell us where and when cats gather', 'Keep bin areas closed and clean'],
      ar: ['أخبرنا بأماكن تجمّع القطط وأوقاته', 'أبقِ مناطق النفايات مغلقة ونظيفة'],
    },
  },
  {
    slug: 'cleaning-disinfection',
    icon: 'sparkle',
    pests: [],
    audiences: ['home', 'business', 'construction'],
    name: { en: 'Cleaning and disinfection', ar: 'التنظيف والتعقيم' },
    short: {
      en: 'Deep, handover and hourly cleaning, arranged through our partners.',
      ar: 'التنظيف العميق والتنظيف عند التسليم والتنظيف بالساعة، عبر شركائنا.',
    },
    intro: {
      en: 'Alongside pest control, we arrange deep cleaning, handover cleaning, hourly and residential cleaning, and disinfection through our partners. All products used are approved by the municipality.',
      ar: 'إلى جانب مكافحة الحشرات، نوفّر عبر شركائنا التنظيف العميق والتنظيف عند التسليم والتنظيف بالساعة وتنظيف المنازل، إضافة إلى التعقيم. وجميع المواد المستخدمة معتمدة من البلدية.',
    },
    meta: {
      en: 'Deep, handover, hourly and residential cleaning and disinfection in Dubai and across the UAE, arranged through our partners.',
      ar: 'التنظيف العميق وعند التسليم وبالساعة وتنظيف المنازل والتعقيم في دبي والإمارات، عبر شركائنا.',
    },
    method: [],
    prep: {
      en: ['Tell us the property size and the cleaning you need', 'Arrange access, water and power for the team'],
      ar: ['أخبرنا بمساحة العقار ونوع التنظيف المطلوب', 'وفّر للفريق إمكانية الدخول والمياه والكهرباء'],
    },
  },
];

export const getService = (slug: string) => SERVICES.find((s) => s.slug === slug);
