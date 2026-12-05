"""검색 키워드용 한국어 표기. 사람들이 실제로 치는 말."""
BRAND_KO = {'logitech': '로지텍', 'razer': '레이저', 'zowie': '조위', 'benq': '벤큐', 'steelseries': '스틸시리즈', 'hyperx': '하이퍼엑스',
 'wooting': '우팅', 'corsair': '커세어', 'ducky': '덕키', 'vaxee': '박시', 'pulsar': '펄사', 'lamzu': '람주', 'finalmouse': '파이널마우스',
 'asus': '에이수스', 'alienware': '에일리언웨어', 'sennheiser': '젠하이저', 'bose': '보스', 'artisan': '아티산', 'endgame gear': '엔드게임기어',
 'glorious': '글로리어스', 'xtrfy': '엑스트파이', 'ninjutso': '닌주츠', 'lethal gaming gear': 'LGG', 'cooler master': '쿨러마스터', 'roccat': '로캣',
 'msi': 'MSI', 'samsung': '삼성', 'lg': 'LG', 'viewsonic': '뷰소닉', 'aoc': '알파스캔 AOC', 'keychron': '키크론', 'varmilo': '바밀로',
 'leopold': '레오폴드', 'audio-technica': '오디오테크니카', 'beyerdynamic': '베이어다이나믹', 'sony': '소니', 'apple': '애플', 'shure': '슈어',
 'moondrop': '문드롭', 'truthear': '트루이어', 'g-wolves': '지울브스', 'zaopin': '자오핀', 'mchose': '엠초즈', 'wlmouse': 'WL마우스',
 'sharkoon': '샤콘', 'hp': 'HP', 'acer': '에이서', 'gigabyte': '기가바이트', 'philips': '필립스', 'cherry': '체리', 'filco': '필코',
 'mionix': '미오닉스', 'fnatic': '프나틱', 'turtle beach': '터틀비치', 'jbl': 'JBL', 'astro': '아스트로', 'xiaomi': '샤오미'}
# norm() 키 기준 제품 별명
PRODUCT_KO = {'hyperxalloyfpspro': '알로이 FPS 프로, 하이퍼엑스 키보드', 'hyperxalloyfps': '알로이 FPS, 하이퍼엑스 키보드', 'asusvg248qe': '에이수스 VG248QE, 144Hz 모니터', 'hyperxcloudiiwireless': '클라우드2 무선, 클라우드 투 와이어리스', 'steelseriesqck': '큐씨케이, 스틸시리즈 장패드', 'duckyone2mini': '덕키 원2 미니, 덕키 미니', 'zowiexl2411': '조위 2411, 144Hz 모니터', 'corsairk70': '커세어 K70', 'hyperxcloudalphas': '클라우드 알파 S', 'hyperxalloyorigins': '알로이 오리진', 'hyperxfurys': '하이퍼엑스 퓨리 S 장패드', 'bosequietcomfort20': '보스 QC20 이어폰', 'hyperxcloudflight': '클라우드 플라이트', 'alienwareaw2518hf': '에일리언웨어 2518HF', 'razerhuntsmanmini': '헌츠맨 미니', 'logitechgproxwireless': '지프로X 무선 헤드셋', 'hyperxcloud2': '클라우드2, 클라우드 투', 'razerblacksharkv2pro': '블랙샤크 V2 프로', 'logitechg915tkl': 'G915 TKL, 로지텍 무선 키보드', 'steelseriesapexpro': '에이펙스 프로, 스틸시리즈 키보드', 'benqxl2411z': '벤큐 2411Z', 'hyperxalloyoriginscore': '알로이 오리진 코어', 'asusrogswiftpg258q': '에이수스 PG258Q', 'sennheisergsp600': '젠하이저 GSP 600', 'razergigantus': '기간투스, 레이저 장패드', 'logitechg715': '로지텍 G715', 'benqxl2546': '벤큐 2546', 'logitechg403': '로지텍 G403, 지403', 'gloriousmodelo': '글로리어스 모델 O', 'razerdeathadderelite': '데스애더 엘리트', 'zowieec2': '조위 EC2', 'artisanhien': '아티산 히엔', 'razervipermini': '바이퍼 미니', 'astroa40': '아스트로 A40', 'razerblacksharkv2': '블랙샤크 V2', 'logitechgprox2lightspeed': '지프로X2 헤드셋', 'lethalgaminggearsaturnpro': 'LGG 새턴 프로', 'alienwareaw2521h': '에일리언웨어 2521H, 360Hz 모니터', 'steelseriesarctis5': '아크티스 5', 'hyperxcloud': '하이퍼엑스 클라우드', 'beyerdynamicdt990pro': '베이어다이나믹 DT 990 프로, DT990', 'artisanhayateotsu': '아티산 하야테 오츠', 'xraypadaquacontrol+': '엑스레이패드 아쿠아 컨트롤 플러스', 'asusvg259qm': '에이수스 VG259QM', 'razerblackwidow': '블랙위도우', 'hyperxcloudiiiwireless': '클라우드3 무선', 'artisanfxzero': '아티산 제로', 'zowieceleritasii': '조위 셀레리타스2', 'steelseries6gv2': '스틸시리즈 6Gv2', 'sennheiserg4mezero': '젠하이저 게임제로', 'logitechg740': '로지텍 G740', 'steelseriesarctis7': '아크티스 7', 'zowiefk1': '조위 FK1', 'benqxl2430t': '벤큐 2430T', 'artisanfxzerosoft': '아티산 제로 소프트', 'logitechg502': '로지텍 G502, 지502', 'logitechg305': '로지텍 G305, 지305', 'beyerdynamicmmx300': '베이어다이나믹 MMX 300', 'beyerdynamicdt770pro': '베이어다이나믹 DT 770 프로, DT770', 'steelseriesarctispro': '아크티스 프로', 'asustufgamingvg259qm': '에이수스 TUF VG259QM', 'aocg2460pf': '알파스캔 G2460PF', 'logitechgproxtkl': '지프로X TKL 키보드', 'hyperxcloudrevolver': '클라우드 리볼버', 'razerdeathadderv2': '데스애더 V2', 'duckyone2': '덕키 원2', 'razergoliathus': '골리아투스, 레이저 장패드', 
 
 'logitechgproxsuperlight': '지슈라, 지프로 슈퍼라이트, 로지텍 슈퍼라이트',
 'logitechgproxsuperlight2': '지슈라2, 슈퍼라이트2, 로지텍 지슈라 2',
 'logitechgproxsuperlight2dex': '지슈라2 덱스, 슈퍼라이트2 DEX',
 'logitechgprowireless': '지프로 무선, 지프로 와이어리스, 로지텍 G PRO 무선',
 'logitechgpro': '로지텍 지프로',
 'logitechg703': '로지텍 G703',
 'zowieec2a': '조위 EC2-A, EC2', 'zowieec2b': '조위 EC2-B, EC2', 'zowieec2c': '조위 EC2-C, EC2', 'zowieec2cw': '조위 EC2-CW 무선',
 'zowieec1a': '조위 EC1-A, EC1', 'zowiefk2': '조위 FK2', 'zowies2': '조위 S2', 'zowieza13': '조위 ZA13',
 'razerdeathadderv3pro': '데스애더 V3 프로, 데브삼프, 레이저 데스애더', 'razerviperv3pro': '바이퍼 V3 프로, 바브삼프, 레이저 바이퍼', 'razerdeathadderv4pro': '데스애더 V4 프로, 데브사프', 'lamzumayax': '람주 마야 X, 마야X',
 'razerviperultimate': '바이퍼 얼티밋, 바얼', 'razerviperv2pro': '바이퍼 V2 프로, 바브이프',
 'wooting60he': '우팅 60HE, 우팅 래피드 트리거', 'wooting60he+': '우팅 60HE+', 'wooting80he': '우팅 80HE',
 'steelseriesapexprotkl': '에이펙스 프로 TKL, 스틸시리즈 래피드 트리거',
 'logitechg640': '로지텍 G640 마우스패드', 'steelseriesqckheavy': 'QcK 헤비, 큐케이 헤비', 'steelseriesqck+': 'QcK+, 큐케이 플러스',
 'zowiegsr': '조위 G-SR 패드', 'zowiegsrse': '조위 G-SR-SE, 지에스알 SE', 'artisanzero': '아티산 제로, 아티잔 제로',
 'artisanhayate': '아티산 하야테', 'vaxeepa': '박시 PA 패드', 'razergigantusv2': '기간투스 V2',
 'hyperxcloudii': '하이퍼엑스 클라우드2, 클라우드 투', 'hyperxcloudalpha': '클라우드 알파', 'hyperxcloudiii': '클라우드3',
 'logitechgprox': '로지텍 G PRO X', 'sennheisergamezero': '젠하이저 게임제로',
 'zowiexl2546': '조위 2546, 240Hz 모니터', 'zowiexl2546k': '조위 2546K, 240Hz 모니터', 'zowiexl2566k': '조위 2566K, 360Hz 모니터', 'zowiexl2566x+': '조위 2566X+, 400Hz 모니터', 'zowiexl2586x+': '조위 2586X+, 600Hz 모니터',
 'zowiexl2540': '조위 2540, 240Hz', 'zowiexl2540k': '조위 2540K', 'zowiexl2411p': '조위 2411P, 144Hz', 'zowiexl2586x': '조위 2586X, 540Hz 모니터',
}
# '게임:아이디소문자' → 한국어로 부르는 이름
NICK_KO = {'counterstrike:donk': '돈크', 'counterstrike:frozen': '프로즌', 'counterstrike:hunter': '헌터', 'counterstrike:jimpphat': '짐팻', 'counterstrike:jl': '제이엘', 'counterstrike:magixx': '매직스', 'counterstrike:w0nderful': '원더풀', 'counterstrike:xantares': '잔타레스', 'counterstrike:zont1x': '존틱스', 'valorant:something': '썸띵', 'valorant:trent': '트렌트', 'valorant:johnqt': '존큐티', 'valorant:keznit': '케즈닛', 'valorant:crashies': '크래시스', 'valorant:mistic': '미스틱', 
 
 'valorant:tenz': '텐지', 'valorant:aspas': '아스파스', 'valorant:demon1': '데몬원', 'valorant:yay': '예이', 'valorant:mako': '마코',
 'valorant:stax': '스택스', 'valorant:rb': '알비', 'valorant:zest': '제스트', 'valorant:buzz': '버즈', 'valorant:t3xture': '텍스처',
 'valorant:lakia': '라키아', 'valorant:munchkin': '먼치킨', 'valorant:sayaplayer': '사야플레이어', 'valorant:chronicle': '크로니클',
 'valorant:derke': '더크', 'valorant:jinggg': '징', 'valorant:sacy': '새시', 'valorant:less': '레스', 'valorant:cned': '씨네드',
 'valorant:boaster': '부스터', 'valorant:zekken': '제켄', 'valorant:cryocells': '크라이오셀스', 'valorant:alfajer': '알파제르',
 'valorant:kaajak': '카작', 'valorant:primmie': '프리미', 'valorant:f0rsaken': '포세이큰', 'valorant:suygetsu': '수이게츠',
 'counterstrike:s1mple': '심플', 'counterstrike:zywoo': '자이우', 'counterstrike:niko': '니코', 'counterstrike:m0nesy': '모네시',
 'counterstrike:ropz': '롭즈', 'counterstrike:sh1ro': '시로', 'counterstrike:twistzz': '트위스츠', 'counterstrike:broky': '브로키',
 'counterstrike:karrigan': '카리건', 'counterstrike:electronic': '일렉트로닉', 'counterstrike:b1t': '빗', 'counterstrike:jame': '제임',
 'counterstrike:glow': '글로우', 'counterstrike:stewie2k': '스튜이2K', 'counterstrike:tarik': '타릭', 'counterstrike:elige': '엘리지',
 'overwatch:carpe': '카르페', 'overwatch:profit': '프로핏', 'overwatch:lip': '립', 'overwatch:jjonak': '쪼낙', 'overwatch:gesture': '제스처',
 'overwatch:saebyeolbe': '새별비', 'overwatch:shu': '슈', 'overwatch:viol2t': '바이올렛', 'overwatch:mano': '마노',
 'overwatch:sinatraa': '시나트라', 'overwatch:leaf': '리프', 'overwatch:kevster': '케브스터',
 'pubg:shroud': '슈라우드',
 'starcraft:flash': '플래시', 'starcraft:bisu': '비수', 'starcraft:jaedong': '제동', 'starcraft:light': '라이트', 'starcraft:rush': '러쉬', 'starcraft:soulkey': '소울키',
 'starcraft:larva': '라바', 'starcraft:mini': '미니', 'starcraft:snow': '스노우', 'starcraft:sharp': '샤프',
 'starcraft2:maru': '마루', 'starcraft2:serral': '세랄', 'starcraft2:rogue': '로그', 'starcraft2:dark': '다크', 'starcraft2:clem': '클렘', 'starcraft2:reynor': '레이너',
 'starcraft2:hero': '히어로', 'starcraft2:byun': '변', 'starcraft2:trap': '트랩', 'starcraft2:solar': '솔라', 'starcraft2:cure': '큐어',
 'warcraft:moon': '문', 'warcraft:lyn': '린', 'warcraft:happy': '해피', 'warcraft:infi': '인피', 'warcraft:grubby': '그러비', 'pubg:heaven': '헤븐', 'apexlegends:imperialhal': '임페리얼할',
}
GAME_ALIAS = {'quake': '퀘이크, 퀘이크', 'thefinals': '더 파이널스, 더 파이널스', 'naraka': '나라카, 나라카', 'crossfire': '크로스파이어, 크파', 'teamfortress': '팀 포트리스 2, 팀포2', 'paladins': '팔라딘스, 팔라딘스', 'smite': '스마이트, 스마이트', 'pubgmobile': '배그 모바일, 배그M', 'mobilelegends': '모바일 레전드, 모바일 레전드', 'freefire': '프리 파이어, 프리파이어', 'wildrift': '와일드 리프트, 와리', 'easportsfc': 'EA FC, EA FC', 'simracing': '심레이싱, 심레이싱', 'splitgate': '스플릿게이트, 스플릿게이트', 'heroes': '히어로즈, 히오스', 'artifact': '아티팩트, 아티팩트', 'arenaofvalor': '펜타스톰, 펜타스톰', 'brawlstars': '브롤스타즈, 브롤', 'clashroyale': '클래시 로얄, 클로', 'chess': '체스, 체스', 'dota2': '도타 2, 도타2', 'rocketleague': '로켓 리그, 로켓리그', 'fortnite': '포트나이트, 포트나이트', 'callofduty': '콜 오브 듀티, 콜옵', 'marvelrivals': '마블 라이벌즈, 마블 라이벌즈', 'deadlock': '데드락, 데드락', 'worldofwarcraft': '월드 오브 워크래프트, 와우', 'osu': 'osu!, osu!', 'fighters': '격투 게임, 격투 게임', 'smash': '대난투, 대난투', 'trackmania': '트랙매니아, 트랙매니아', 'hearthstone': '하스스톤, 하스스톤', 'halo': '헤일로, 헤일로', 'leagueoflegends': '리그 오브 레전드, 롤', 'starcraft2': '스타2, 스타크래프트2, 스투', 'starcraft': '스타, 스타1, 브루드워, 스타크래프트 리마스터', 'warcraft': '워크3, 워3, 워크래프트3', 'ageofempires': 'AoE, 에이지 오브 엠파이어, 에오엠', 'stormgate': '스톰게이트', 'valorant': '발로, 발로란트', 'counterstrike': 'CS2, 카스, 카운터스트라이크', 'pubg': '배그, 배틀그라운드',
 'overwatch': '옵치, 오버워치', 'apexlegends': '에펙, 에이펙스', 'rainbowsix': '레식, 레인보우식스'}

# 2026-12-05 한국 선수 한글 읽기 추가
NICK_KO['overwatch:fate'] = '페이트'
NICK_KO['overwatch:rascal'] = '라스칼'
NICK_KO['overwatch:fissure'] = '피셔'
NICK_KO['overwatch:bumper'] = '범퍼'
NICK_KO['overwatch:decay'] = '디케이'
NICK_KO['overwatch:haksal'] = '학살'
NICK_KO['overwatch:heesu'] = '희수'
NICK_KO['overwatch:hotba'] = '핫바'
NICK_KO['overwatch:janus'] = '야누스'
NICK_KO['overwatch:jihun'] = '지훈'
NICK_KO['overwatch:jmac'] = '제이맥'
NICK_KO['overwatch:krillin'] = '크릴린'
NICK_KO['overwatch:luffy'] = '루피'
NICK_KO['overwatch:nenne'] = '네네'
NICK_KO['overwatch:neko'] = '네코'
NICK_KO['overwatch:pine'] = '파인'
NICK_KO['overwatch:sayaplayer'] = '사야플레이어'
NICK_KO['overwatch:stitch'] = '스티치'
NICK_KO['overwatch:ttuba'] = '뚜바'
NICK_KO['overwatch:whybe'] = '와이비'
NICK_KO['overwatch:yaki'] = '야키'
NICK_KO['overwatch:ado'] = '아도'
NICK_KO['overwatch:anamo'] = '아나모'
NICK_KO['overwatch:arhan'] = '아르한'
NICK_KO['overwatch:ark'] = '아크'
NICK_KO['overwatch:aimgod'] = '에임갓'
NICK_KO['overwatch:bebe'] = '베베'
NICK_KO['overwatch:bunny'] = '버니'
NICK_KO['overwatch:choihyobin'] = '최효빈'
NICK_KO['overwatch:dding'] = '띵'
NICK_KO['overwatch:decal'] = '데칼'
NICK_KO['overwatch:dreamer'] = '드리머'
NICK_KO['overwatch:effect'] = '이펙트'
NICK_KO['overwatch:fatal'] = '페이탈'
NICK_KO['overwatch:gangnamjin'] = '강남진'
NICK_KO['overwatch:glister'] = '글리스터'
NICK_KO['overwatch:godsb'] = '갓스비'
NICK_KO['overwatch:lastro'] = '라스트로'
NICK_KO['overwatch:meko'] = '메코'
NICK_KO['overwatch:myunb0ng'] = '면봉'
NICK_KO['overwatch:na1st'] = '나이스트'
NICK_KO['overwatch:nest'] = '네스트'
NICK_KO['overwatch:peka'] = '페카'
NICK_KO['overwatch:revenge'] = '리벤지'
NICK_KO['overwatch:ria'] = '리아'
NICK_KO['overwatch:rio'] = '리오'
NICK_KO['overwatch:schwi'] = '슈비'
NICK_KO['overwatch:selly'] = '셀리'
NICK_KO['overwatch:seominsoo'] = '서민수'
NICK_KO['overwatch:slime'] = '슬라임'
NICK_KO['overwatch:smurf'] = '스머프'
NICK_KO['overwatch:spectra'] = '스펙트라'
NICK_KO['overwatch:vindaim'] = '빈다임'
NICK_KO['overwatch:whoru'] = '후알유'
NICK_KO['valorant:kanade'] = '카나데'
NICK_KO['valorant:beyn'] = '베인'
NICK_KO['valorant:flashback'] = '플래시백'
NICK_KO['valorant:gangpin'] = '강핀'
NICK_KO['valorant:glow'] = '글로우'
NICK_KO['valorant:intro'] = '인트로'
NICK_KO['valorant:k1ng'] = '킹'
NICK_KO['valorant:kaoru'] = '카오루'
NICK_KO['valorant:mint'] = '민트'
NICK_KO['valorant:rap1d'] = '래피드'
NICK_KO['valorant:sungjin'] = '성진'
NICK_KO['valorant:xeta'] = '제타'
NICK_KO['valorant:beomjun'] = '범준'
NICK_KO['valorant:pr0xy'] = '프록시'
NICK_KO['valorant:pine'] = '파인'
NICK_KO['valorant:bunny'] = '버니'
NICK_KO['apexlegends:obly'] = '오블리'
