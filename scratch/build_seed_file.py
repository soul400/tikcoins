import csv
import pycountry
import json
from pathlib import Path

# Load coverage matrix
cov_map = {}
with open('coverage_matrix.csv', mode='r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        cov_map[row['ISO']] = row

ar_country_map = {
    'AFG': 'أفغانستان', 'ALB': 'ألبانيا', 'DZA': 'الجزائر', 'AND': 'أندورا', 'AGO': 'أنغولا',
    'ARG': 'الأرجنتين', 'ARM': 'أرمينيا', 'AUS': 'أستراليا', 'AUT': 'النمسا', 'AZE': 'أذربيجان',
    'BHS': 'البهاما', 'BHR': 'البحرين', 'BGD': 'بنغلاديش', 'BRB': 'باربادوس', 'BLR': 'بيلاروسيا',
    'BEL': 'بلجيكا', 'BLZ': 'بليز', 'BEN': 'بنين', 'BTN': 'بوتان', 'BOL': 'بوليفيا',
    'BIH': 'البوسنة والهرسك', 'BWA': 'بوتسوانا', 'BRA': 'البرازيل', 'BRN': 'بروناي', 'BGR': 'بلغاريا',
    'BFA': 'بوركينا فاسو', 'BDI': 'بوروندي', 'CPV': 'الرأس الأخضر', 'KHM': 'كمبوديا', 'CMR': 'الكاميرون',
    'CAN': 'كندا', 'CAF': 'جمهورية إفريقيا الوسطى', 'TCD': 'تشاد', 'CHL': 'تشيلي', 'CHN': 'الصين',
    'COL': 'كولومبيا', 'COM': 'جزر القمر', 'COG': 'الكونغو', 'COD': 'الكونغو الديمقراطية', 'CRI': 'كوستاريكا',
    'CIV': 'ساحل العاج', 'HRV': 'كرواتيا', 'CUB': 'كوبا', 'CYP': 'قبرص', 'CZE': 'التشيك',
    'DNK': 'الدنمارك', 'DJI': 'جيبوتي', 'DMA': 'دومينيكا', 'DOM': 'جمهورية الدومينيكان', 'ECU': 'الإكوادور',
    'EGY': 'مصر', 'SLV': 'السلفادور', 'GNQ': 'غينيا الاستوائية', 'ERI': 'إريتريا', 'EST': 'إستونيا',
    'SWZ': 'إسواتيني', 'ETH': 'إثيوبيا', 'FJI': 'فيجي', 'FIN': 'فنلندا', 'FRA': 'فرنسا',
    'GAB': 'الغابون', 'GMB': 'غامبيا', 'GEO': 'جورجيا', 'DEU': 'ألمانيا', 'GHA': 'غانا',
    'GRC': 'اليونان', 'GRD': 'غرينادا', 'GTM': 'غواتيمالا', 'GIN': 'غينيا', 'GNB': 'غينيا بيساو',
    'GUY': 'غيانا', 'HTI': 'هايتي', 'HND': 'هندوراس', 'HUN': 'المجر', 'ISL': 'آيسلندا',
    'IND': 'الهند', 'IDN': 'إندونيسيا', 'IRN': 'إيران', 'IRQ': 'العراق', 'IRL': 'أيرلندا',
    'ISR': 'إسرائيل', 'ITA': 'إيطاليا', 'JAM': 'جامايكا', 'JPN': 'اليابان', 'JOR': 'الأردن',
    'KAZ': 'كازاخستان', 'KEN': 'كينيا', 'KIR': 'كيريباتي', 'PRK': 'كوريا الشمالية', 'KOR': 'كوريا الجنوبية',
    'KWT': 'الكويت', 'KGZ': 'قيرغيزستان', 'LAO': 'لاوس', 'LVA': 'لاتفيا', 'LBN': 'لبنان',
    'LSO': 'ليسوتو', 'LBR': 'ليبيريا', 'LBY': 'ليبيا', 'LIE': 'ليختنشتاين', 'LTU': 'ليتوانيا',
    'LUX': 'لوكسمبورغ', 'MDG': 'مدغشقر', 'MWI': 'مالاوي', 'MYS': 'ماليزيا', 'MDV': 'جزر المالديف',
    'MLI': 'مالي', 'MLT': 'مالطا', 'MHL': 'جزر مارشال', 'MRT': 'موريتانيا', 'MUS': 'موريشيوس',
    'MEX': 'المكسيك', 'FSM': 'ميكرونيزيا', 'MDA': 'مولدوفا', 'MCO': 'موناكو', 'MNG': 'منغوليا',
    'MNE': 'الجبل الأسود', 'MAR': 'المغرب', 'MOZ': 'موزمبيق', 'MMR': 'ميانمار', 'NAM': 'ناميبيا',
    'NRU': 'ناورو', 'NPL': 'نيبال', 'NLD': 'هولندا', 'NZL': 'نيوزيلندا', 'NIC': 'نيكاراغوا',
    'NER': 'النيجر', 'NGA': 'نيجيريا', 'MKD': 'مقدونيا الشمالية', 'NOR': 'النرويج', 'OMN': 'عمان',
    'PAK': 'باكستان', 'PLW': 'بالاو', 'PAN': 'بنما', 'PNG': 'بابوا غينيا الجديدة', 'PRY': 'باراغواي',
    'PER': 'بيرو', 'PHL': 'الفلبين', 'POL': 'بولندا', 'PRT': 'البرتغال', 'QAT': 'قطر',
    'ROU': 'رومانيا', 'RUS': 'روسيا', 'RWA': 'رواندا', 'KNA': 'سانت كيتس ونيفيس', 'LCA': 'سانت لوسيا',
    'VCT': 'سانت فنسنت والغرينادين', 'WSM': 'ساموا', 'SMR': 'سان مارينو', 'STP': 'ساو تومي وبرينسيب', 'SAU': 'السعودية',
    'SEN': 'السنغال', 'SRB': 'صربيا', 'SYC': 'سيشل', 'SLE': 'سيراليون', 'SGP': 'سنغافورة',
    'SVK': 'سلوفاكيا', 'SVN': 'سلوفينيا', 'SLB': 'جزر سليمان', 'SOM': 'الصومال', 'ZAF': 'جنوب إفريقيا',
    'SSD': 'جنوب السودان', 'ESP': 'إسبانيا', 'LKA': 'سريلانكا', 'SDN': 'السودان', 'SUR': 'سورينام',
    'SWE': 'السويد', 'CHE': 'سويسرا', 'SYR': 'سوريا', 'TWN': 'تايوان', 'TJK': 'طاجيكستان',
    'TZA': 'تنزانيا', 'THA': 'تايلاند', 'TLS': 'تيمور الشرقية', 'TGO': 'توغو', 'TON': 'تونغا',
    'TTO': 'ترينيداد وتوباغو', 'TUN': 'تونس', 'TUR': 'تركيا', 'TKM': 'تركمانستان', 'TUV': 'توفالو',
    'UGA': 'أوغندا', 'UKR': 'أوكرانيا', 'ARE': 'الإمارات العربية المتحدة', 'GBR': 'المملكة المتحدة', 'USA': 'الولايات المتحدة',
    'URY': 'أوروغواي', 'UZB': 'أوزبكستان', 'VUT': 'فانواتو', 'VAT': 'الفاتيكان', 'VEN': 'فنزويلا',
    'VNM': 'فيتنام', 'YEM': 'اليمن', 'ZMB': 'زامبيا', 'ZWE': 'زيمبابوي', 'PSE': 'فلسطين',
    'HKG': 'هونغ كونغ', 'MAC': 'ماكاو', 'PRI': 'بورتوريكو'
}

ar_curr_map = {
    'USD': 'دولار أمريكي', 'EUR': 'يورو', 'GBP': 'جنيه إسترليني', 'JPY': 'ين ياباني', 'CHF': 'فرنك سويسري',
    'CAD': 'دولار كندي', 'AUD': 'دولار أسترالي', 'NZD': 'دولار نيوزيلندي', 'CNY': 'يوان صيني', 'INR': 'روبية هندية',
    'BRL': 'ريال برازيلي', 'RUB': 'روبل روسي', 'KRW': 'وون كوري جنوبي', 'SGD': 'دولار سنغافوري', 'HKD': 'دولار هونغ كونغ',
    'NOK': 'كرونة نرويجية', 'SEK': 'كرونة سويدية', 'DKK': 'كرونة دنماركية', 'PLN': 'زلوتي بولندي', 'TRY': 'ليرة تركية',
    'ZAR': 'راند جنوب إفريقي', 'MXN': 'بيزو مكسيكي', 'SAR': 'ريال سعودي', 'AED': 'درهم إماراتي', 'QAR': 'ريال قطري',
    'KWD': 'دينار كويتي', 'OMR': 'ريال عماني', 'BHD': 'دينار بحريني', 'EGP': 'جنيه مصري', 'IQD': 'دينار عراقي',
    'LBP': 'ليرة لبنانية', 'SYP': 'ليرة سورية', 'JOD': 'دينار أردني', 'SDG': 'جنيه سوداني', 'DZD': 'دينار جزائري',
    'MAD': 'درهم مغربي', 'TND': 'دينار تونسي', 'LYD': 'دينار ليبي', 'IRR': 'ريال إيراني', 'YER': 'ريال يمني',
    'ARS': 'بيزو أرجنتيني', 'CUP': 'بيزو كوبي', 'VES': 'بوليفار فنزويلي', 'NGN': 'نايرا نيجيرية', 'GHS': 'سيدي غاني',
    'KES': 'شلن كيني', 'ETH': 'بير إثيوبي', 'ETB': 'بير إثيوبي', 'PKR': 'روبية باكستانية', 'IDR': 'روبية إندونيسية',
    'MYR': 'رينغيت ماليزي', 'THB': 'بات تايلاندي', 'VND': 'دونغ فيتنامي', 'PHP': 'بيزو فلبيني', 'ILS': 'شيكل إسرائيلي',
    'CLP': 'بيزو تشيلي', 'COP': 'بيزو كولومبي', 'PEN': 'سول بيروفي', 'UYU': 'بيزو أوروغواي', 'HUF': 'فورنت مجري',
    'CZK': 'كرونة تشيكية', 'RON': 'ليو روماني', 'BGN': 'ليف بلغاري', 'UAH': 'هريفنيا أوكرانية', 'KZT': 'تينغ كازاخستاني',
    'XOF': 'فرنك غرب إفريقيا', 'XAF': 'فرنك وسط إفريقيا', 'XCD': 'دولار شرق الكاريبي', 'BND': 'دولار بروناي',
    'DOP': 'بيزو دومينيكاني', 'CRC': 'كولون كوستاريكي', 'GTQ': 'كيتزال غواتيمالي', 'HNL': 'ليمبيرا هندوراسية',
    'NIO': 'كوردوبا نيكاراغوية', 'PAB': 'بالبوا بنمية', 'BOB': 'بوليفيانو بوليفي', 'PYG': 'غواراني باراغواياني',
    'AFN': 'أفغاني', 'ALL': 'ليك ألباني', 'AMD': 'درام أرميني', 'ANG': 'غيلدر الأنتيل الهولندية', 'AOA': 'كوانزا أنغولي',
    'AWG': 'فلورين أروبي', 'AZN': 'مانات أذربيجاني', 'BAM': 'مارك بوسني', 'BBD': 'دولار بربادوسي', 'BDT': 'تاكا بنغلاديشية',
    'BIF': 'فرنك بوروندي', 'BMD': 'دولار برمودي', 'BSD': 'دولار بهامي', 'BTN': 'نغولتروم بوتاني', 'BWP': 'بولا بوتسوانية',
    'BYN': 'روبل بيلاروسي', 'BZD': 'دولار بليزي', 'CDF': 'فرنك كونغولي', 'CVE': 'إسكودو الرأس الأخضر', 'DJF': 'فرنك جيبوتي',
    'ERN': 'ناكفا إريترية', 'FJD': 'دولار فيجي', 'FKP': 'جنيه جزر فوكلاند', 'GEL': 'لاري جورجي',
    'GIP': 'جنيه جبل طارق', 'GMD': 'دالاسي غامبي', 'GNF': 'فرنك غيني', 'GYD': 'دولار غياني', 'HTG': 'غورد هايتي',
    'ISK': 'كرونا آيسلندية', 'JMD': 'دولار جامايكي', 'KGS': 'سوم قيرغيزي', 'KHR': 'ريال كمبودي', 'KMF': 'فرنك قمري',
    'KPW': 'وون كوري شمالي', 'KYD': 'دولار جزر كايمان', 'LAK': 'كيب لاوسي', 'LKR': 'روبية سريلانكية', 'LRD': 'دولار ليبيري',
    'LSL': 'لوتي ليسوتو', 'MDL': 'ليو مولدوفي', 'MGA': 'أرياري مدغشقري', 'MKD': 'دينار مقدوني', 'MMK': 'كيات ميانماري',
    'MNT': 'توغروغ منغولي', 'MOP': 'باتاكا ماكاوية', 'MRU': 'أوقية موريتانية', 'MUR': 'روبية موريشيوسية', 'MVR': 'روفيا مالديفية',
    'MWK': 'كواشا ملاوية', 'MZN': 'متكال موزمبيقي', 'NAD': 'دولار ناميبي', 'NPR': 'روبية نيبالية', 'PGK': 'كينا بابوا غينيا',
    'RSD': 'دينار صربي', 'RWF': 'فرنك رواندي', 'SBD': 'دولار جزر سليمان', 'SCR': 'روبية سيشيلية', 'SOS': 'شلن صومالي',
    'SRD': 'دولار سورينامي', 'STN': 'دوبرا ساو تومي', 'SZL': 'ليلانغيني إسواتيني', 'TJS': 'ساماني طاجيكي', 'TMT': 'مانات تركماني',
    'TOP': 'بانغا تونغية', 'TTD': 'دولار ترينيداد', 'TZS': 'شلن تنزاني', 'UGX': 'شلن أوغندي', 'UZS': 'سوم أوزبكستاني',
    'VUV': 'فاتو فانواتي', 'WST': 'تالا ساموية', 'XPF': 'فرنك سي إف بي', 'ZMW': 'كواشا زامبية', 'ZWL': 'دولار زيمبابوي'
}

providers = [
    {
        "provider_name": "Frankfurter (ECB)",
        "provider_type": "OFFICIAL",
        "api_endpoint": "https://api.frankfurter.app/latest?from=USD",
        "reliability_tier": "INSTITUTIONAL",
        "is_active": True,
    },
    {
        "provider_name": "ExchangeRate-API",
        "provider_type": "OFFICIAL",
        "api_endpoint": "https://open.er-api.com/v6/latest/USD",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    },
    {
        "provider_name": "Open Exchange Rates",
        "provider_type": "OFFICIAL",
        "api_endpoint": "https://openexchangerates.org/api/latest.json",
        "reliability_tier": "COMMERCIAL",
        "is_active": False,
    },
    {
        "provider_name": "Bluelytics",
        "provider_type": "PARALLEL",
        "api_endpoint": "https://api.bluelytics.com.ar/v2/latest",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    },
    {
        "provider_name": "DolarApi",
        "provider_type": "PARALLEL",
        "api_endpoint": "https://dolarapi.com/v1/dolares/blue",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    },
    {
        "provider_name": "elTOQUE",
        "provider_type": "PARALLEL",
        "api_endpoint": "https://api.eltoque.com",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    },
    {
        "provider_name": "Monierate",
        "provider_type": "PARALLEL",
        "api_endpoint": "https://api.monierate.com",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    },
    {
        "provider_name": "ECAP / Cash Market",
        "provider_type": "PARALLEL",
        "api_endpoint": "https://lirarate.org/wp-json/lira/v1/rates",
        "reliability_tier": "COMMERCIAL",
        "is_active": True,
    }
]

region_map = {
    'Africa': ['DZA', 'EGY', 'LBY', 'MAR', 'SDN', 'TUN', 'NGA', 'ETH', 'ZAF', 'KEN', 'GHA', 'AGO', 'BWA', 'CMR', 'CIV', 'COD', 'COG', 'GAB', 'GIN', 'MDG', 'MOZ', 'NAM', 'RWA', 'SEN', 'SLE', 'SOM', 'SSD', 'TZA', 'UGA', 'ZMB', 'ZWE', 'BEN', 'BFA', 'BDI', 'CPV', 'CAF', 'TCD', 'COM', 'DJI', 'GNQ', 'ERI', 'SWZ', 'GMB', 'GNB', 'LSO', 'LBR', 'MWI', 'MLI', 'MRT', 'MUS', 'NER', 'STP', 'SYC', 'TGO'],
    'Americas': ['USA', 'CAN', 'MEX', 'BRA', 'ARG', 'COL', 'CHL', 'PER', 'VEN', 'ECU', 'BOL', 'PRY', 'URY', 'CUB', 'DOM', 'GTM', 'HND', 'NIC', 'CRI', 'PAN', 'JAM', 'TTO', 'HTI', 'BHS', 'BRB', 'BLZ', 'GUY', 'SUR', 'SLV', 'ATG', 'DMA', 'GRD', 'KNA', 'LCA', 'VCT', 'PRI'],
    'Asia': ['CHN', 'JPN', 'IND', 'IDN', 'PAK', 'BGD', 'PHL', 'VNM', 'IRN', 'TUR', 'THA', 'MMR', 'KOR', 'IRQ', 'AFG', 'SAU', 'UZB', 'MYS', 'YEM', 'NPL', 'PRK', 'TWN', 'SYR', 'LKA', 'KAZ', 'KHM', 'JOR', 'AZE', 'ARE', 'TJK', 'ISR', 'LAO', 'LBN', 'KGZ', 'TKM', 'SGP', 'OMN', 'PSE', 'KWT', 'GEO', 'MNG', 'ARM', 'QAT', 'BHR', 'TLS', 'BTN', 'MDV', 'BRN', 'HKG', 'MAC'],
    'Europe': ['RUS', 'DEU', 'GBR', 'FRA', 'ITA', 'ESP', 'UKR', 'POL', 'ROU', 'NLD', 'BEL', 'CZE', 'GRC', 'PRT', 'SWE', 'HUN', 'BLR', 'AUT', 'CHE', 'SRB', 'BGR', 'DNK', 'FIN', 'SVK', 'NOR', 'IRL', 'HRV', 'BIH', 'MDA', 'ALB', 'LTU', 'MKD', 'SVN', 'LVA', 'EST', 'MNE', 'LUX', 'MLT', 'ISL', 'AND', 'LIE', 'MCO', 'SMR', 'VAT'],
    'Oceania': ['AUS', 'PNG', 'NZL', 'FJI', 'SLB', 'VUT', 'WSM', 'KIR', 'FSM', 'TON', 'MHL', 'PLW', 'TUV', 'NRU']
}

def get_region(iso3):
    for r, iso_list in region_map.items():
        if iso3 in iso_list:
            return r
    return 'Global'

VERIFIED_PARALLEL_ISOS = {'ARG', 'CUB', 'NGA', 'LBN', 'VEN'}

all_countries = []
seen_countries = set()

for c in pycountry.countries:
    iso3 = c.alpha_3
    iso2 = c.alpha_2
    numeric = getattr(c, 'numeric', None)
    name_en = c.name
    name_ar = ar_country_map.get(iso3, cov_map.get(iso3, {}).get('Country', name_en))
    region = get_region(iso3)
    has_parallel = iso3 in VERIFIED_PARALLEL_ISOS
    
    if iso3 in ('EGY', 'TUR', 'PAK', 'DZA', 'IRN'):
        has_parallel = False
        
    all_countries.append({
        'iso_alpha2': iso2,
        'iso_alpha3': iso3,
        'iso_numeric': numeric,
        'country_name_ar': name_ar,
        'country_name_en': name_en,
        'region': region,
        'subregion': region,
        'territory_type': 'Sovereign State' if hasattr(c, 'alpha_3') and numeric else 'Territory',
        'status': 'Active',
        'has_active_parallel_market': has_parallel
    })
    seen_countries.add(iso3)

all_currencies = []
seen_curr = set()
for curr in pycountry.currencies:
    code = curr.alpha_3
    name_en = curr.name
    name_ar = ar_curr_map.get(code, name_en)
    
    primary_country = 'USA'
    for c in all_countries:
        if c['iso_alpha2'][:2] == code[:2]:
            primary_country = c['iso_alpha3']
            break
            
    if code == 'EUR': primary_country = 'DEU'
    elif code == 'USD': primary_country = 'USA'
    elif code == 'GBP': primary_country = 'GBR'
    elif code == 'JPY': primary_country = 'JPN'
    elif code == 'CHF': primary_country = 'CHE'
    elif code == 'AUD': primary_country = 'AUS'
    elif code == 'CAD': primary_country = 'CAN'
    elif code == 'CNY': primary_country = 'CHN'
    elif code == 'INR': primary_country = 'IND'
    elif code == 'RUB': primary_country = 'RUS'
    elif code == 'BRL': primary_country = 'BRA'
    elif code == 'SAR': primary_country = 'SAU'
    elif code == 'AED': primary_country = 'ARE'
    elif code == 'EGP': primary_country = 'EGY'
    elif code == 'ARS': primary_country = 'ARG'
    elif code == 'NGN': primary_country = 'NGA'
    elif code == 'LBP': primary_country = 'LBN'
    elif code == 'CUP': primary_country = 'CUB'
    elif code == 'XOF': primary_country = 'SEN'
    elif code == 'XAF': primary_country = 'CMR'
    elif code == 'XCD': primary_country = 'ATG'
    
    regime = 'Managed Float'
    if code in ('USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'SEK', 'NOK', 'NZD'):
        regime = 'Free Float'
    elif code in ('SAR', 'AED', 'QAR', 'BHD', 'OMR', 'JOD'):
        regime = 'Pegged'
    elif code in ('ARS', 'CUP', 'LBP', 'VES'):
        regime = 'Dual Rate'
    elif code in ('EGP', 'DZD', 'SYP', 'SDG', 'NGN'):
        regime = 'Managed Float'

    all_currencies.append({
        'iso_code': code,
        'currency_name_ar': name_ar,
        'currency_name_en': name_en,
        'country_iso_alpha3': primary_country,
        'fx_regime': regime,
        'minor_unit': 2,
        'symbol': code,
        'is_active': True,
        'is_historical': False
    })
    seen_curr.add(code)

all_usages = []
euro_countries = ['DEU', 'FRA', 'ITA', 'ESP', 'NLD', 'BEL', 'AUT', 'GRC', 'PRT', 'FIN', 'IRL', 'SVK', 'LTU', 'SVN', 'LVA', 'EST', 'CYP', 'MLT', 'LUX', 'HRV', 'BGR']
for ec in euro_countries:
    if ec in seen_countries:
        all_usages.append({
            'currency_iso': 'EUR',
            'country_iso_alpha3': ec,
            'usage_type': 'LEGAL_TENDER',
            'is_official': True
        })

xof_countries = ['BEN', 'BFA', 'CIV', 'GNB', 'MLI', 'NER', 'SEN', 'TGO']
for xc in xof_countries:
    if xc in seen_countries:
        all_usages.append({
            'currency_iso': 'XOF',
            'country_iso_alpha3': xc,
            'usage_type': 'LEGAL_TENDER',
            'is_official': True
        })

xaf_countries = ['CMR', 'CAF', 'TCD', 'COG', 'GNQ', 'GAB']
for xc in xaf_countries:
    if xc in seen_countries:
        all_usages.append({
            'currency_iso': 'XAF',
            'country_iso_alpha3': xc,
            'usage_type': 'LEGAL_TENDER',
            'is_official': True
        })

def py_dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=4).replace(': true', ': True').replace(': false', ': False').replace(': null', ': None')

out_path = Path('src/database/seed_data.py')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('# Global FX Intelligence Seed Data (P1 Reference Architecture)\n')
    f.write('# Generated according to ISO 3166-1, ISO 4217, and Master Development Blueprint v1.0\n')
    f.write('import sys\n')
    f.write('from pathlib import Path\n')
    f.write('sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))\n\n')
    f.write('import asyncio\n')
    f.write('from sqlalchemy import select\n')
    f.write('from src.database.connection import AsyncSessionLocal, init_db\n')
    f.write('from src.database.models import Country, Currency, CurrencyUsage, ExchangeRateProvider\n\n')
    
    f.write('PROVIDERS_DATA = ' + py_dump(providers) + '\n\n')
    f.write('COUNTRIES_DATA = ' + py_dump(all_countries) + '\n\n')
    f.write('CURRENCIES_DATA = ' + py_dump(all_currencies) + '\n\n')
    f.write('CURRENCY_USAGES_DATA = ' + py_dump(all_usages) + '\n\n')
    
    f.write('''
async def seed_providers(session):
    for item in PROVIDERS_DATA:
        stmt = select(ExchangeRateProvider).where(ExchangeRateProvider.provider_name == item["provider_name"])
        res = await session.execute(stmt)
        existing = res.scalar_one_or_none()
        if not existing:
            provider = ExchangeRateProvider(**item)
            session.add(provider)
    await session.commit()


async def seed_countries(session):
    for item in COUNTRIES_DATA:
        stmt = select(Country).where(Country.iso_alpha3 == item["iso_alpha3"])
        res = await session.execute(stmt)
        existing = res.scalar_one_or_none()
        if not existing:
            country = Country(**item)
            session.add(country)
        else:
            existing.country_name_ar = item["country_name_ar"]
            existing.country_name_en = item["country_name_en"]
            existing.region = item["region"]
            existing.subregion = item["subregion"]
            existing.territory_type = item["territory_type"]
            existing.status = item["status"]
            existing.has_active_parallel_market = item["has_active_parallel_market"]
    await session.commit()


async def seed_currencies(session):
    for item in CURRENCIES_DATA:
        stmt = select(Currency).where(Currency.iso_code == item["iso_code"])
        res = await session.execute(stmt)
        existing = res.scalar_one_or_none()
        if not existing:
            currency = Currency(**item)
            session.add(currency)
        else:
            existing.currency_name_ar = item["currency_name_ar"]
            existing.currency_name_en = item["currency_name_en"]
            existing.country_iso_alpha3 = item["country_iso_alpha3"]
            existing.fx_regime = item["fx_regime"]
            existing.is_active = item["is_active"]
    await session.commit()


async def seed_currency_usages(session):
    for item in CURRENCY_USAGES_DATA:
        stmt = select(CurrencyUsage).where(
            CurrencyUsage.currency_iso == item["currency_iso"],
            CurrencyUsage.country_iso_alpha3 == item["country_iso_alpha3"]
        )
        res = await session.execute(stmt)
        existing = res.scalar_one_or_none()
        if not existing:
            usage = CurrencyUsage(**item)
            session.add(usage)
    await session.commit()


async def seed_all(session=None):
    if session is not None:
        await seed_providers(session)
        await seed_countries(session)
        await seed_currencies(session)
        await seed_currency_usages(session)
    else:
        await init_db()
        async with AsyncSessionLocal() as session:
            await seed_providers(session)
            await seed_countries(session)
            await seed_currencies(session)
            await seed_currency_usages(session)


if __name__ == "__main__":
    asyncio.run(seed_all())
''')

print("Successfully written to", out_path)
