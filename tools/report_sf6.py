"""레버 vs 레버리스 vs 패드 글의 숫자 다시 세기: python3 tools/report_sf6.py
자료: GameWith 캡콤컵12 48명 표(2026-09-14 갱신). jp=1 은 일본 선수. 결승 순위는 saiganak 2026-04-11 보도."""
import collections
R = '''pad|NuckleDu|DualSense Edge|0
pad|Dual Kevin|DualSense Edge|0
pad|Caba|DualSense Edge|0
pad|JuicyJoe|DualSense Edge|0
pad|Blaz|DualSense Edge|0
pad|MenaRD|DualSense|0
pad|Hinao|DualSense|1
pad|Travis Styles|DualSense|0
pad|LUGABO|DualSense|0
pad|Tashi|Xbox|0
pad|EndingWalker|Xbox|0
pad|YONANGEL|Xbox|0
pad|JabhiM|Xbox|0
pad|Kilzyou|Void Gaming DualSense Custom|0
less|Kawano|Hit Box ULTRA|1
less|Tokido|Hit Box ULTRA|1
less|JAK|Hit Box ULTRA|0
less|RainPro|Razer Kitsune|0
less|Deiver|Razer Kitsune|0
less|Gachikun|Punk Workshop R14|1
less|Momochi|ZENAIM 시제품|1
less|Itabashi Zangief|Li.TERAS|1
less|LeShar|Make Keyboard Pro|0
less|NL|ASI VM6R S24|0
less|Sahara|GlimPearl|1
less|Hotdog29|KatsuGear|0
less|DakCorgi|Make Stick Pro|0
less|Lexx|DRMFTG JS|0
less|Xerna|Roro Otaku Studio|0
less|lllRaihanlll|TIKITAKA M5|0
less|NotPedro|REV40|0
stick|Higuchi|AFG|1
stick|Kobayan|AFG|1
stick|YHC-Mochi|AFG|1
stick|Kincho|FS-24|1
stick|Jiewa|FS-24|0
stick|Pugera|PWS FS ver.PGR|1
stick|XiaoHai|Obsidian 2|0
stick|Big Bird|Obsidian 2|0
stick|Ryukichi|Obsidian|1
stick|Shaka|Obsidian|0
stick|Fuudo|Panthera|1
stick|Bravery|Panthera|0
stick|Micky|Sapphire|0
stick|AngryBird|HAYABUSA|0
stick|ARMAKOF|Fighting Stick a|0
stick|Chris T|4TW|0
stick|Vxvao|8BitDo|0'''
R = [x.split('|') for x in R.splitlines()]
print('전체', len(R), collections.Counter(r[0] for r in R))
print('일본', collections.Counter(r[0] for r in R if r[3] == '1'), '해외', collections.Counter(r[0] for r in R if r[3] == '0'))
for k in ('pad', 'less', 'stick'):
    c = collections.Counter(r[2] for r in R if r[0] == k); print(k, '제품 종류', len(c), c.most_common(5))
