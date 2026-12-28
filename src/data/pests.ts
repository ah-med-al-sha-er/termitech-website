/**
 * PEST GUIDE — field-guide entries for /guide/ and /guide/<slug>/, in English and Arabic.
 * `id` lines match the red numbered markers on each specimen illustration, in order.
 * General, well-established guidance only; treatment details live in services.ts.
 */
import type { L } from '../i18n';
import type { SpecimenName } from './specimens';

export interface Pest {
  slug: string;
  specimen: SpecimenName;
  /** Service slug that treats this pest */
  service: string;
  name: L;
  latin: string;
  summary: L;
  facts: { label: L; value: L }[];
  id: L<string[]>;
  signs: L<string[]>;
  risk: L;
  prevention: L<string[]>;
  emergency?: L;
  /** Overrides the linked service's one-line summary where it does not fit this pest. */
  treat?: L;
}

const F = {
  size: { en: 'Size', ar: 'الحجم' },
  active: { en: 'Active', ar: 'النشاط' },
};

export const PESTS: Pest[] = [
  {
    slug: 'termites',
    specimen: 'termite',
    service: 'termite-control',
    name: { en: 'Termites', ar: 'النمل الأبيض' },
    latin: 'Blattodea · Termitoidae',
    summary: {
      en: 'Wood-eating insects that can damage a building for months before they are noticed.',
      ar: 'حشرات تتغذى على الخشب، وقد تُتلف المبنى لأشهر قبل أن يلاحظها أحد.',
    },
    facts: [
      { label: F.size, value: { en: 'Workers about 3–6 mm', ar: 'الشغالات نحو 3–6 مم' } },
      { label: F.active, value: { en: 'Year-round, out of sight', ar: 'طوال العام بعيداً عن الأنظار' } },
    ],
    id: {
      en: ['Straight, bead-like antennae', 'Broad waist with no pinch between thorax and abdomen'],
      ar: ['قرون استشعار مستقيمة تشبه حبات الخرز', 'خصر عريض دون تضيّق بين الصدر والبطن'],
    },
    signs: {
      en: [
        'Mud tubes on walls, foundations or skirting',
        'Wood that sounds hollow or crumbles',
        'Bubbling paint or sagging door frames',
        'Discarded wings near windows and doors',
      ],
      ar: [
        'أنابيب طينية على الجدران أو الأساسات أو الحواف السفلية',
        'خشب يُصدر صوتاً أجوف أو يتفتت',
        'طلاء منتفخ أو إطارات أبواب متشوهة',
        'أجنحة متساقطة قرب النوافذ والأبواب',
      ],
    },
    risk: {
      en: 'Colonies work out of sight inside walls, floors and furniture. By the time damage shows, repairs can be extensive.',
      ar: 'تعمل المستعمرات بعيداً عن الأنظار داخل الجدران والأرضيات والأثاث، وحين يظهر الضرر قد تكون الإصلاحات كبيرة.',
    },
    prevention: {
      en: [
        'Fix leaks and keep soil around the building dry',
        'Keep timber, cardboard and debris away from walls',
        'Avoid direct contact between wood and soil',
        'Book a professional inspection once a year',
      ],
      ar: [
        'أصلح التسربات وحافظ على جفاف التربة حول المبنى',
        'أبعد الأخشاب والكرتون والمخلفات عن الجدران',
        'تجنّب ملامسة الخشب للتربة مباشرة',
        'احجز معاينة متخصصة مرة كل عام',
      ],
    },
  },
  {
    slug: 'cockroaches',
    specimen: 'cockroach',
    service: 'general-pest-control',
    name: { en: 'Cockroaches', ar: 'الصراصير' },
    latin: 'Blattella germanica · Periplaneta americana',
    summary: {
      en: 'Fast-breeding insects that live around kitchens, drains and bathrooms.',
      ar: 'حشرات سريعة التكاثر تعيش حول المطابخ والمصارف ودورات المياه.',
    },
    facts: [
      { label: F.size, value: { en: 'German 1.3–1.6 cm · American about 4 cm', ar: 'الألماني 1.3–1.6 سم · الأمريكي نحو 4 سم' } },
      { label: F.active, value: { en: 'Mostly at night', ar: 'ليلاً في الغالب' } },
    ],
    id: {
      en: ['Two dark stripes behind the head (German cockroach)', 'Long, whip-like antennae'],
      ar: ['خطان داكنان خلف الرأس (الصرصور الألماني)', 'قرون استشعار طويلة كالسوط'],
    },
    signs: {
      en: [
        'Droppings like ground pepper or coffee grounds',
        'Brown egg cases in cupboards and corners',
        'A musty smell in enclosed spaces',
        'Sightings at night near sinks and drains',
      ],
      ar: [
        'فضلات تشبه الفلفل المطحون أو تفل القهوة',
        'أكياس بيض بنية في الخزائن والزوايا',
        'رائحة عفنة في الأماكن المغلقة',
        'ظهورها ليلاً قرب الأحواض والمصارف',
      ],
    },
    risk: {
      en: 'Cockroaches carry bacteria onto food and surfaces, and their droppings and shed skins can trigger allergies and asthma.',
      ar: 'تنقل الصراصير البكتيريا إلى الطعام والأسطح، وقد تُثير فضلاتها وجلودها المنسلخة الحساسية والربو.',
    },
    prevention: {
      en: [
        'Store food sealed and clean up crumbs and grease',
        'Empty bins daily and keep drains covered',
        'Fix dripping taps and leaks',
        'Seal gaps around pipes and cabinets',
      ],
      ar: [
        'احفظ الطعام في عبوات محكمة ونظّف الفتات والدهون',
        'أفرغ سلال النفايات يومياً وأبقِ المصارف مغطاة',
        'أصلح الصنابير التي تقطر والتسربات',
        'اسدد الفتحات حول الأنابيب والخزائن',
      ],
    },
  },
  {
    slug: 'ants',
    specimen: 'ant',
    service: 'general-pest-control',
    name: { en: 'Ants', ar: 'النمل' },
    latin: 'Formicidae',
    summary: {
      en: 'Colony insects that follow scent trails to food and water.',
      ar: 'حشرات تعيش في مستعمرات وتتبع مسارات الرائحة إلى الطعام والماء.',
    },
    facts: [
      { label: F.size, value: { en: 'Most household species 1.5–5 mm', ar: 'معظم الأنواع المنزلية 1.5–5 مم' } },
      { label: F.active, value: { en: 'Year-round, peaking in warm months', ar: 'طوال العام، ويزداد في الأشهر الحارة' } },
    ],
    id: {
      en: ['Elbowed antennae', 'Narrow, pinched waist'],
      ar: ['قرون استشعار مرفقية الشكل', 'خصر نحيل ضيق'],
    },
    signs: {
      en: [
        'Trails along walls, counters or skirting',
        'Small piles of soil or debris near cracks',
        'Winged ants indoors',
      ],
      ar: [
        'مسارات نمل على الجدران أو أسطح العمل أو الحواف السفلية',
        'أكوام صغيرة من التراب أو الفتات قرب الشقوق',
        'نمل مجنح داخل المبنى',
      ],
    },
    risk: {
      en: 'Ants contaminate food and can nest inside walls and electrical fittings. A few species sting or bite.',
      ar: 'يلوّث النمل الطعام وقد يعشش داخل الجدران والتجهيزات الكهربائية، وبعض أنواعه يلسع أو يعض.',
    },
    prevention: {
      en: [
        'Wipe up spills and crumbs promptly',
        'Keep sweet foods and pet food sealed',
        'Seal cracks around doors, windows and pipes',
        'Trim plants that touch the building',
      ],
      ar: [
        'امسح السوائل المسكوبة والفتات فوراً',
        'أحكم إغلاق الأطعمة الحلوة وطعام الحيوانات الأليفة',
        'اسدد الشقوق حول الأبواب والنوافذ والأنابيب',
        'قلّم النباتات الملامسة للمبنى',
      ],
    },
  },
  {
    slug: 'bed-bugs',
    specimen: 'bed-bug',
    service: 'bed-bug-treatment',
    name: { en: 'Bed bugs', ar: 'بق الفراش' },
    latin: 'Cimex lectularius',
    summary: {
      en: 'Flat, night-feeding insects that hide close to where people sleep.',
      ar: 'حشرات مسطحة تتغذى ليلاً وتختبئ قرب أماكن النوم.',
    },
    facts: [
      { label: F.size, value: { en: 'Adults about 5 mm, the size of an apple seed', ar: 'البالغة نحو 5 مم، بحجم بذرة التفاح' } },
      { label: F.active, value: { en: 'At night', ar: 'ليلاً' } },
    ],
    id: {
      en: ['Flat, oval, reddish-brown body', 'Wing pads only, so bed bugs cannot fly'],
      ar: ['جسم مسطح بيضاوي بني محمر', 'بقايا أجنحة صغيرة فقط، لذا لا يطير'],
    },
    signs: {
      en: [
        'Small rust-coloured spots on sheets and mattress seams',
        'Shed skins and tiny pale eggs in crevices',
        'Itchy bites, often in lines or clusters',
        'A sweet, musty smell in heavy infestations',
      ],
      ar: [
        'بقع صغيرة بلون الصدأ على الملاءات ودروز المراتب',
        'جلود منسلخة وبيوض صغيرة باهتة في الشقوق',
        'لدغات مثيرة للحكة، غالباً في صفوف أو مجموعات',
        'رائحة عفنة حلوة في الإصابات الشديدة',
      ],
    },
    risk: {
      en: 'Bed bugs are not known to spread disease, but their bites cause itching and lost sleep, and they travel easily in luggage and furniture.',
      ar: 'لا يُعرف عن بق الفراش أنه ينقل الأمراض، لكن لدغاته تسبب الحكة وقلة النوم، وينتقل بسهولة عبر الأمتعة والأثاث.',
    },
    prevention: {
      en: [
        'Check hotel beds and keep luggage off the floor',
        'Wash travel clothes on a hot cycle when you return',
        'Inspect second-hand furniture before bringing it home',
        'Reduce clutter around beds',
      ],
      ar: [
        'افحص أسرّة الفنادق وأبقِ الأمتعة بعيداً عن الأرض',
        'اغسل ملابس السفر بماء ساخن عند العودة',
        'افحص الأثاث المستعمل قبل إدخاله إلى المنزل',
        'قلّل الأغراض المتراكمة حول الأسرّة',
      ],
    },
  },
  {
    slug: 'mosquitoes',
    specimen: 'mosquito',
    service: 'flying-insect-control',
    treat: {
      en: 'Fogging with municipality-approved products, plus advice on removing the standing water where mosquitoes breed.',
      ar: 'رش ضبابي بمنتجات معتمدة من البلدية، مع إرشادات لإزالة المياه الراكدة التي يتكاثر فيها البعوض.',
    },
    name: { en: 'Mosquitoes', ar: 'البعوض' },
    latin: 'Culicidae',
    summary: {
      en: 'Biting insects that breed in even small amounts of standing water.',
      ar: 'حشرات لاسعة تتكاثر حتى في الكميات الصغيرة من المياه الراكدة.',
    },
    facts: [
      { label: F.size, value: { en: '3–6 mm', ar: '3–6 مم' } },
      { label: F.active, value: { en: 'Dawn and dusk; some by day', ar: 'الفجر والغسق، وبعضها نهاراً' } },
    ],
    id: {
      en: ['Long, piercing mouthparts', 'Long, slender legs, banded in some species'],
      ar: ['خرطوم طويل ثاقب', 'أرجل طويلة نحيلة، مخططة في بعض الأنواع'],
    },
    signs: {
      en: [
        'Bites, especially at dawn and dusk',
        'Larvae wriggling in standing water',
        'A high-pitched whine at night',
      ],
      ar: ['لدغات، خاصة عند الفجر والغسق', 'يرقات تتحرك في المياه الراكدة', 'طنين حاد في الليل'],
    },
    risk: {
      en: 'Mosquitoes can transmit disease as well as cause itchy bites. Control starts with removing the water they breed in.',
      ar: 'قد ينقل البعوض الأمراض إلى جانب لدغاته المزعجة، وتبدأ المكافحة بإزالة المياه التي يتكاثر فيها.',
    },
    prevention: {
      en: [
        'Empty plant saucers, buckets and containers weekly',
        'Check AC drip trays and drains for standing water',
        'Keep water tanks covered',
        'Fit or repair window and door screens',
      ],
      ar: [
        'أفرغ صحون النباتات والدلاء والأوعية أسبوعياً',
        'افحص صواني تصريف المكيفات والمصارف بحثاً عن مياه راكدة',
        'أبقِ خزانات المياه مغطاة',
        'ركّب شبكات النوافذ والأبواب أو أصلحها',
      ],
    },
  },
  {
    slug: 'flies',
    specimen: 'house-fly',
    service: 'flying-insect-control',
    name: { en: 'House flies', ar: 'الذباب المنزلي' },
    latin: 'Musca domestica',
    summary: {
      en: 'Flies that breed in waste and carry germs from bins to food.',
      ar: 'ذباب يتكاثر في النفايات وينقل الجراثيم من الحاويات إلى الطعام.',
    },
    facts: [
      { label: F.size, value: { en: '6–7 mm', ar: '6–7 مم' } },
      { label: F.active, value: { en: 'Daytime', ar: 'نهاراً' } },
    ],
    id: {
      en: ['Four dark stripes on the thorax', 'Large compound eyes'],
      ar: ['أربعة خطوط داكنة على الصدر', 'عينان مركبتان كبيرتان'],
    },
    signs: {
      en: [
        'Flies gathering around bins and food areas',
        'Small dark specks on walls and light fittings',
        'Maggots in waste or drains',
      ],
      ar: [
        'تجمّع الذباب حول حاويات النفايات وأماكن الطعام',
        'نقاط داكنة صغيرة على الجدران ووحدات الإنارة',
        'يرقات في النفايات أو المصارف',
      ],
    },
    risk: {
      en: 'House flies carry germs from waste to food and preparation surfaces, which makes them a particular concern for kitchens and food businesses.',
      ar: 'ينقل الذباب المنزلي الجراثيم من النفايات إلى الطعام وأسطح التحضير، لذا يمثل مصدر قلق خاص للمطابخ ومنشآت الأغذية.',
    },
    prevention: {
      en: [
        'Use bins with tight lids and empty them often',
        'Clean food spills and preparation areas promptly',
        'Fit screens to windows and doors',
        'Use electric fly killers in commercial kitchens',
      ],
      ar: [
        'استخدم حاويات بأغطية محكمة وأفرغها باستمرار',
        'نظّف بقايا الطعام وأماكن التحضير فوراً',
        'ركّب الشبكات على النوافذ والأبواب',
        'استخدم أجهزة صعق الذباب في المطابخ التجارية',
      ],
    },
  },
  {
    slug: 'rodents',
    specimen: 'rat',
    service: 'rodent-control',
    name: { en: 'Rats and mice', ar: 'الجرذان والفئران' },
    latin: 'Rattus spp. · Mus musculus',
    summary: {
      en: 'Fast-breeding rodents that contaminate food and gnaw through wiring.',
      ar: 'قوارض سريعة التكاثر تلوّث الطعام وتقضم الأسلاك.',
    },
    facts: [
      { label: F.size, value: { en: 'Mice 7–10 cm · rats 16–25 cm, plus tail', ar: 'الفئران 7–10 سم · الجرذان 16–25 سم، دون الذيل' } },
      { label: F.active, value: { en: 'Mostly at night', ar: 'ليلاً في الغالب' } },
    ],
    id: {
      en: ['Long, scaly tail', 'Prominent ears and long whiskers'],
      ar: ['ذيل طويل حرشفي', 'أذنان بارزتان وشوارب طويلة'],
    },
    signs: {
      en: [
        'Droppings along walls and in cupboards',
        'Gnaw marks on packaging, wood or cables',
        'Greasy smears along regular routes',
        'Scratching in ceilings or walls at night',
      ],
      ar: [
        'فضلات على امتداد الجدران وفي الخزائن',
        'آثار قضم على العبوات أو الخشب أو الكابلات',
        'آثار دهنية على امتداد مساراتها المعتادة',
        'أصوات خدش ليلاً في الأسقف أو الجدران',
      ],
    },
    risk: {
      en: 'Rodents spread disease through droppings and urine, spoil stock and gnaw cables, which can start fires.',
      ar: 'تنشر القوارض الأمراض عبر فضلاتها وبولها، وتُتلف البضائع، وتقضم الكابلات بما قد يسبب حريقاً.',
    },
    prevention: {
      en: [
        'Seal gaps by pipes and doors; mice fit through pencil-width gaps',
        'Store food and stock off the floor in sealed containers',
        'Keep bin areas clean with lids closed',
        'Clear clutter and overgrown planting',
      ],
      ar: [
        'اسدد الفتحات حول الأنابيب والأبواب، فالفأر يمر من فتحة بعرض قلم الرصاص',
        'خزّن الطعام والبضائع بعيداً عن الأرض في عبوات محكمة',
        'حافظ على نظافة مناطق النفايات وأبقِ أغطيتها مغلقة',
        'أزل الأغراض المتراكمة والنباتات الكثيفة',
      ],
    },
  },
  {
    slug: 'bees-wasps',
    specimen: 'wasp',
    service: 'bee-wasp-removal',
    name: { en: 'Bees and wasps', ar: 'النحل والدبابير' },
    latin: 'Hymenoptera',
    summary: {
      en: 'Stinging insects that become a hazard when they nest near people.',
      ar: 'حشرات لاسعة تصبح خطراً عندما تعشش قرب الناس.',
    },
    facts: [
      { label: F.size, value: { en: 'Honey bee 12–15 mm · hornets up to 35 mm', ar: 'نحل العسل 12–15 مم · الدبابير الكبيرة حتى 35 مم' } },
      { label: F.active, value: { en: 'Daytime, warmer months', ar: 'نهاراً، في الأشهر الأكثر دفئاً' } },
    ],
    id: {
      en: ['Narrow “wasp waist”', 'Banded abdomen'],
      ar: ['خصر نحيل يميّز الدبابير', 'بطن مخطط'],
    },
    signs: {
      en: [
        'A steady stream of insects in and out of one spot',
        'Nests under eaves, in roof spaces, walls or AC units',
        'More activity around gardens, pools and bins',
      ],
      ar: [
        'حركة مستمرة للحشرات دخولاً وخروجاً من موضع واحد',
        'أعشاش تحت حواف الأسطح أو في العليّات أو الجدران أو وحدات التكييف',
        'نشاط متزايد حول الحدائق والمسابح وحاويات النفايات',
      ],
    },
    risk: {
      en: 'Stings are painful and can cause severe allergic reactions in some people. Disturbing a nest can provoke a defensive swarm.',
      ar: 'اللسعات مؤلمة وقد تسبب تفاعلات تحسسية شديدة لدى بعض الأشخاص، وقد يؤدي إزعاج العش إلى هجوم جماعي دفاعي.',
    },
    prevention: {
      en: [
        'Never disturb, block or spray a nest yourself',
        'Keep food and drinks covered outdoors',
        'Seal openings in eaves and walls',
        'Call a professional as soon as you notice a nest',
      ],
      ar: [
        'لا تحاول إزعاج العش أو سدّه أو رشّه بنفسك',
        'غطِّ الطعام والمشروبات في الأماكن الخارجية',
        'اسدد الفتحات في حواف الأسطح والجدران',
        'اتصل بمختص فور ملاحظتك للعش',
      ],
    },
  },
  {
    slug: 'snakes',
    specimen: 'snake',
    service: 'snake-lizard-control',
    name: { en: 'Snakes', ar: 'الثعابين' },
    latin: 'Serpentes',
    summary: {
      en: 'Shy reptiles drawn to shelter, water and the rodents they hunt.',
      ar: 'زواحف حذرة تجذبها المخابئ ومصادر المياه والقوارض التي تصطادها.',
    },
    facts: [
      { label: F.size, value: { en: 'Varies widely by species', ar: 'يختلف كثيراً بحسب النوع' } },
      { label: F.active, value: { en: 'Warmer months; often dusk and night', ar: 'الأشهر الدافئة، وغالباً عند الغسق وليلاً' } },
    ],
    id: { en: [], ar: [] },
    signs: {
      en: [
        'Shed skins near walls, rocks or storage',
        'Tracks in sand around the property',
        'A rise in rodents, which attract snakes',
      ],
      ar: [
        'جلود منسلخة قرب الجدران أو الصخور أو المخازن',
        'آثار زحف على الرمال حول العقار',
        'ازدياد القوارض التي تجذب الثعابين',
      ],
    },
    risk: {
      en: 'Several snakes found in the UAE are venomous, and a bite needs urgent medical care. Treat every snake as dangerous.',
      ar: 'بعض أنواع الثعابين في الإمارات سامّة، ولدغتها تستدعي رعاية طبية عاجلة، لذا تعامل مع أي ثعبان على أنه خطير.',
    },
    prevention: {
      en: [
        'Clear rubble, stacked materials and long grass',
        'Seal gaps under doors and around pipes',
        'Control rodents, their main food source',
      ],
      ar: [
        'أزل الركام والمواد المكدسة والأعشاب الطويلة',
        'اسدد الفتحات أسفل الأبواب وحول الأنابيب',
        'كافح القوارض، فهي مصدر غذائها الرئيسي',
      ],
    },
    emergency: {
      en: 'If someone is bitten, call 998 for an ambulance immediately.',
      ar: 'في حال التعرض للدغة، اتصل فوراً بالإسعاف على الرقم 998.',
    },
  },
  {
    slug: 'lizards',
    specimen: 'gecko',
    service: 'snake-lizard-control',
    name: { en: 'Lizards and geckos', ar: 'السحالي والأبراص' },
    latin: 'Gekkonidae',
    summary: {
      en: 'Harmless insect-eaters that many people prefer to keep outdoors.',
      ar: 'زواحف غير مؤذية تتغذى على الحشرات، ويفضّل كثيرون إبقاءها خارج المنزل.',
    },
    facts: [
      { label: F.size, value: { en: 'House geckos 8–13 cm with tail', ar: 'البرص المنزلي 8–13 سم مع الذيل' } },
      { label: F.active, value: { en: 'At night, near lights', ar: 'ليلاً، قرب مصادر الإضاءة' } },
    ],
    id: {
      en: ['Adhesive toe pads for climbing walls', 'Large eyes suited to night activity'],
      ar: ['وسائد لاصقة في الأصابع لتسلق الجدران', 'عينان كبيرتان تناسبان النشاط الليلي'],
    },
    signs: {
      en: [
        'Small dark droppings with a white tip',
        'Sightings near lights, windows and AC units',
        'Shed skin in corners',
      ],
      ar: [
        'فضلات صغيرة داكنة ذات طرف أبيض',
        'مشاهدتها قرب الإضاءة والنوافذ ووحدات التكييف',
        'جلود منسلخة في الزوايا',
      ],
    },
    risk: {
      en: 'Geckos are harmless and eat insects, but their droppings stain surfaces. A lot of geckos usually means a lot of insects.',
      ar: 'الأبراص غير مؤذية وتتغذى على الحشرات، لكن فضلاتها تُلطّخ الأسطح، وكثرتها تدل عادةً على كثرة الحشرات.',
    },
    prevention: {
      en: [
        'Reduce insects, their food source',
        'Seal gaps around windows, doors and AC units',
        'Use outdoor lighting that attracts fewer insects',
      ],
      ar: [
        'قلّل الحشرات، فهي مصدر غذائها',
        'اسدد الفتحات حول النوافذ والأبواب ووحدات التكييف',
        'استخدم في الخارج إضاءة أقل جذباً للحشرات',
      ],
    },
  },
  {
    slug: 'pigeons',
    specimen: 'pigeon',
    service: 'bird-control',
    name: { en: 'Pigeons', ar: 'الحمام' },
    latin: 'Columba livia',
    summary: {
      en: 'Urban birds whose roosting and nesting foul buildings and block drains.',
      ar: 'طيور حضرية تتسبب أماكن جثومها وأعشاشها في اتساخ المباني وانسداد المصارف.',
    },
    facts: [
      { label: F.size, value: { en: 'About 30–35 cm', ar: 'نحو 30–35 سم' } },
      { label: F.active, value: { en: 'Daytime', ar: 'نهاراً' } },
    ],
    id: { en: ['Two dark bars across each wing'], ar: ['شريطان داكنان على كل جناح'] },
    signs: {
      en: [
        'Droppings on ledges, balconies and AC units',
        'Nests and debris behind units or on window sills',
        'Cooing and feathers around rooftops',
      ],
      ar: [
        'فضلات على الحواف والشرفات ووحدات التكييف',
        'أعشاش ومخلفات خلف الوحدات أو على حواف النوافذ',
        'هديل وريش حول الأسطح',
      ],
    },
    risk: {
      en: 'Droppings are corrosive and unhygienic, damaging facades and equipment, and nesting material can block gutters and drains.',
      ar: 'الفضلات مسببة للتآكل وغير صحية وتُلحق الضرر بالواجهات والمعدات، وقد تسد مواد الأعشاش المزاريب والمصارف.',
    },
    prevention: {
      en: [
        'Do not feed pigeons',
        'Close gaps and ledges where they roost',
        'Clean droppings regularly, wearing protection',
        'Install spikes or netting on problem areas',
      ],
      ar: [
        'لا تُطعم الحمام',
        'أغلق الفتحات والحواف التي يجثم عليها',
        'نظّف الفضلات بانتظام مع ارتداء وسائل الوقاية',
        'ركّب الأشواك أو الشباك في المناطق المتضررة',
      ],
    },
  },
];

export const getPest = (slug: string) => PESTS.find((p) => p.slug === slug);
