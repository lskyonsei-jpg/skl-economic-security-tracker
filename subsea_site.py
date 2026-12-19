"""해저케이블 두 패널(틀은 publish_site.page()).

- 패널 3 미-중(subsea.html): 2000년 이후 태평양 망, 사라진 연결, 미국과 중국의 위치(비중, 중개 중심성, 해역, 지도).
- 패널 4 영-미(subsea_ukus.html): 1850년 이후 주권국 망, 사라진 연결, 중심 이동(비중, 중개 중심성, 해역, 지도).
2026-12-19 한 페이지를 둘로 나누고, 한쪽에만 있던 기능을 반대편에도 넣었다(2-4 지도와 2-5 우회 거리는 미-중에만).
그림: subsea_pacific.py(망), subsea_ghost.py(미-중 사라진 연결), subsea_history.py(영-미 시계열, 지도, 사라진 연결), subsea_uscn.py(미-중 시계열, 지도).
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_ghost as gh
import subsea_history as hi
import subsea_pacific as pac
import subsea_uscn as uc

UKUS_GHOST = Path(__file__).resolve().parent / "data" / "seed" / "subsea_ukus_ghost_20261219.json"

# ---------------- 패널 3 미-중 ----------------
TEXT_C = {'제목': '태평양 해저케이블 네트워크',
 '태그': ['해저케이블 네트워크의 안보화', '미중 클럽 간 분절화', '연결국가의 부상'],
 '요약': '미국과 중국을 직접 잇는 해저케이블은 2019년 이후 개통분에서 사라졌고, 미국은 착지, 운영, 중개에서 중국을 앞선다. 2000~2018년 개통 41건 중 미중 직결은 4건이었으나 2019~2026년 개통 17건과 2030년까지의 계획을 더한 38건에는 한 건도 없다. 2020~2024년 개통분의 미국 착지 비중은 63%로 중국(13%)의 약 5배이고, 미국의 중개 중심성은 2009~2028년 0.36~0.42로 중국(0.02 미만)을 크게 웃돈다.',
 '1 제목': '2000년 이후 태평양 해저케이블 망',
 '1 설명': '2019년 이후 개통된 케이블에서는 미국과 중국의 직접 연결 노선이 사라지면서 양국의 군집 분리가 나타났으며, 2030년까지 개통 예정인 계획 케이블을 추가하더라도 이 분리 구조는 유지된다. 2000년부터 2018년 사이에 개통된 케이블에서는 미국과 중국이 같은 군집에 속했으나, 2019년부터 2026년 사이에 개통된 케이블에는 양국을 직접 연결하는 노선이 없다. 2030년까지의 계획 케이블을 더한 결과에서도 미국과 중국을 직접 연결하는 노선은 없으며, 한국과 호주는 미국 군집에, 말레이시아와 베트남, 태국은 중국 군집에 속하고 싱가포르와 인도네시아는 별도의 군집을 이룬다.',
 '1B 설명': '연결 강도를 케이블 수 기준으로 측정하더라도 2019년 이후 미국과 중국 간 직접 연결이 사라지면서 양국은 기존과 달리 서로 다른 군집으로 분리된다. 2000년부터 2018년까지는 미국과 중국을 직접 잇는 케이블이 4건이었고 양국은 같은 군집에 속했다. 그러나 2019년 이후에는 두 나라를 직접 잇는 케이블이 없으며, 2030년까지의 계획 케이블을 포함하면 미국, 일본, 대만, 한국, 호주가 하나의 군집을 이루고 중국은 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국과 함께 별도의 군집에 속한다.',
 '2 제목': '사라진 연결',
 '2-1 제목': '해저케이블 망에 나타난 사라진 연결',
 '2-1 설명': '2019년 이후 개통 예정이던 계획 중 무산된 연결은 미국과 중국 구간에 집중되어 있으며, 양국을 연결하려던 계획 3건은 모두 안보 사유로 무산되었다.',
 '2-4 제목': '사라진 경로와 대체 경로',
 '2-4 설명': '무산된 경로가 홍콩에 집중된 반면, 미국이 새로 구축한 대체 경로는 남중국해 외곽을 우회하는 구조로 재편되었다. 사라진 경로 5개 중 4개는 홍콩을 목적지로 삼았으며, 대체 경로는 대만, 필리핀, 괌을 경유하여 남중국해 바깥으로 우회한다.',
 '2-5 제목': '남중국해 우회에 따른 거리 변화',
 '2-5 설명': '남중국해 우회에 따른 거리 증가 비용은 일본과 싱가포르 구간에서 크게 나타나지만, 미국과 싱가포르 구간에서는 우회 경로가 오히려 더 짧다. 실제로 Apricot은 남중국해를 통과하는 케이블보다 1,600~1,900 km 길다.',
 '3 제목': '2000년 이후 미국과 중국의 위치',
 '3-1 제목': '신규 케이블의 미국 대 중국 비중', '3-1 설명': '미국은 착지 비중에서 2015년 이후, 운영사 비중에서 2020년 이후 개통분부터 중국을 크게 앞선다. 착지 비중은 2010~2014년 중국 44%, 미국 22%에서 2015~2019년 미국 40%, 중국 20%로 뒤집혔고 2020~2024년 미국 63%, 중국 13%로 벌어졌다. 운영사 비중은 2010~2019년 두 나라가 10~14%로 비슷했고 2020~2024년 미국 33%, 중국 5%로 벌어졌으며, 2025~2030년 개통 예정분까지 더해도 미국 37%, 중국 4%다. 제조사 비중은 2015~2019년(각 20%)을 빼면 모든 시기 미국이 앞선다.',
 '3-2 제목': '주권국 간 중개 중심성',
 '3-2 설명': '미국의 중개 중심성은 2009~2028년 0.36~0.42를 유지했고, 중국은 0.02 아래에 머문다. 중국은 2009년 이후 10개국과 연결됐지만 그 상대국들이 서로 직접 이어져 있어 중국을 거쳐야 닿는 경로가 거의 없다. 2029년 미국 값이 0.30으로 낮아지는 것은 그해 개통 예정인 계획 8건이 망에 더해지기 때문이며, 빠지는 케이블이 없는 30년 창에서도 같이 낮아진다.',
 '3-3 제목': '신규 케이블의 해역 구성',
 '3-3 설명': '남중국해를 주 해역으로 지나는 신규 케이블 비중은 2010~2014년 67%에서 2020~2024년 25%로 낮아졌고, 같은 기간 태평양이 주 해역인 케이블은 11%에서 63%로 늘었다. 태평양 횡단 케이블은 2000~2024년 5년마다 1~3건이었으나 2025~2030년 개통 예정분까지 더하면 8건이다.',
 '3-4 제목': '시기별 태평양 망 지도',
 '3-4 설명': '미중 직결 선은 시기 1에만 있고, 연결 수 1위는 시기 1 미국에서 시기 2 싱가포르로 바뀌었다. 2000~2018년 개통분에서 미국은 18개국과 연결돼 1위였으며, 2019~2026년 개통분에서는 싱가포르 12개국, 미국 11개국, 2030년까지 계획을 더하면 싱가포르 17개국, 인도네시아 14개국 순이다.',
 '기준 1': '분석 대상은 모든 착지국이 아시아와 태평양에 위치하고, 미국, 중국, 일본, 한국, 대만, 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국, 호주 중 2개국 이상에 착지하는 국제 해저케이블이다. 분류 시 홍콩은 중국에, 괌은 미국에 포함했다.',
 '기준 2': 'TeleGeography 지도 저장소에 기록된 2011년 9월부터 2022년 6월까지의 361회 이력에서 각 케이블의 최초 계획 등재 시점, 당시 착지국, 개통 예정 연도를 추출했다. 2011년 9월 시점에 이미 계획으로 등재되어 있던 6건은 2016년까지 발표된 계획으로 분류했다.',
 '기준 3': '각 계획의 최종 결과는 2026년 12월 지도와 대조하여 판정했다. 지도에서 삭제되고 개통 기록이 없으면 취소, 최초 계획에 포함된 국가가 제외되면 경로 수정, 최초 예정보다 2년 이상 늦게 개통하면 지연으로 분류했다.',
 '기준 4': '취소 및 변경 사유는 공개 문서를 통해 확인했다. HK-G는 미국 심사가 완료되기 전에 철회되어 사유를 직접 명시한 문서가 없으며, MYTHIC은 지도에서 삭제되었으나 2018년 개통 기록이 확인되어 취소 건수에서 제외했다.',
 '기준 5': '우회 거리는 케이블 경로 좌표상 두 착지점 사이의 최단 경로를 두 지점 간의 직선 거리로 나눈 값으로 산출했다. 경로 좌표는 지도 표시용 개략도이므로 실제 길이와 차이가 있을 수 있으며, Echo의 아시아 구간은 아직 운용되지 않는다.',
 '기준 6': '네트워크 그림에서 원의 크기는 연결 강도를, 선의 굵기는 해당 시기 전체 용량 중 비중을 나타낸다. 선의 값은 케이블 설계 용량을 착지국 수에서 1을 뺀 값으로 나누어 합산한 수치이며, 원이 한가운데에 가까울수록 그 시기 연결 중심성이 높다(중심에서의 거리 = √(1 − 연결 중심성), 그 시기 최댓값 = 1). 원의 방향은 세 시기에 같게 두고 같은 군집끼리 모았으며, 방향 자체는 해석하지 않는다.',
 '기준 7': '지도에 최초 등재된 날짜는 실제 공식 발표일과 다를 수 있으며, 2022년 7월부터 2024년 3월까지는 지도 기록이 존재하지 않는다. 계획 용량이 확인되는 사례는 미국과 홍콩을 연결하는 4건뿐이므로 사라진 연결의 규모는 케이블 수로 집계했다.',
 '기준 8': '시기 2-2는 2019년부터 2026년까지 개통된 케이블에 TeleGeography 2026년 12월 지도에 계획으로 등재된 케이블 21건(개통 예정 2026~2030년)을 더해 구성한 연결망이다. 분석에서는 설계 용량이 공개되지 않은 5건을 제외했고, 운영사가 최소 설계 용량만 밝힌 경우에는 해당 값을 적용했다.',
 '기준 9': 'A 버전은 두 국가에 함께 착지한 케이블 수를 선의 값으로 설정해 용량 미공개 케이블까지 빠짐없이 포함하고 세 시기를 같은 척도로 비교하도록 구성했다. 설계 용량을 쓰지 않으므로 용량이 공개되지 않은 케이블 8건이 분석에 포함되며, 선의 굵기와 원의 크기가 케이블 수를 그대로 나타내므로 세 시기의 연결 구조를 같은 기준으로 비교할 수 있다. 군집은 가중 Louvain 방법을 난수 50개로 반복 실행해 모듈성이 가장 높은 분할을 선택했다.',
 '기준 10': '미국과 중국의 위치(비중, 중개 중심성, 해역, 지도)는 망 그림과 같은 79건을 대상으로 했다. 비중은 개통 5년 단위로 묶었고 2025~2030년은 계획 21건을 포함한다. 착지 비중은 미국 또는 중국 영역에 한 곳이라도 착지한 케이블의 비율이다. 운영사 비중은 TeleGeography 소유사마다 본사 소재국을 GLEIF 법인 등기, 회사 공식 자료, 공시로 확인한 뒤 케이블 1건을 소유사 수로 나눠 배분했다. 버뮤다, 홍콩 같은 해외 영토 등기는 주권국에 넣었고, 국적을 확인하지 못한 몫(시기별 2~13%)은 분모에 남겼다. 제조사 비중은 공급사가 확인된 63건만 분모로 했다.', '기준 11': '중개 중심성은 그 해까지 최근 25년 안에 개통한 케이블로 국가 망을 만들고(같은 케이블에 착지한 국가끼리 모두 연결) 정규화 매개 중심성을 계산했다. 25년은 FCC CSRIC IV 보고서(2014, 18쪽)의 해저케이블 시스템 통상 계획 상업 수명이고, 띠는 20~30년이다. 대상이 2000년 이후 개통분이라 2019년까지는 세 창의 값이 같다. 계획 케이블은 2026년 이후 연도에만 넣었다.', '기준 12': '해역은 TeleGeography 지도 경로 좌표를 IHO 해역 경계(Marine Regions IHO Sea Areas v3)와 겹쳐 케이블마다 해역별 경로 길이를 구하고, 해역을 8개 묶음으로 모아 가장 긴 묶음을 주 해역으로 정했다. 경로 좌표가 없는 CHUS는 해역 구성에서 뺐다. 태평양 횡단은 미국 본토, 알래스카, 하와이 중 한 곳과 아시아에 함께 착지한 케이블이다.', '기준 13': '시기별 지도는 망 그림의 세 시기와 같고, 원 크기는 연결된 국가 수다. 국가 위치는 대표 좌표이며 캐나다(Vancouver)와 멕시코(Rosarito)는 TeleGeography 착지점 좌표를 썼다.'}

SOURCES_C = [
    ("TeleGeography Submarine Cable Map 저장소 기록(2011.9~2022.6, 361회)", "https://github.com/cee-mnitin/www.submarinecablemap.com"),
    ("TeleGeography Submarine Cable Map(2026.12 수집, CC BY-NC-SA 3.0)", "https://www.submarinecablemap.com/"),
    ("Internet Archive, submarinecablemap.com 케이블 목록 사본(2021.8~2026.7)", "https://web.archive.org/web/2026*/www.submarinecablemap.com/api/v3/cable/all.json"),
    ("U.S. DOJ(2020), Team Telecom Recommends that the FCC Deny Pacific Light Cable Network System's Hong Kong Undersea Cable Connection", "https://www.justice.gov/opa/pr/team-telecom-recommends-fcc-deny-pacific-light-cable-network-system-s-hong-kong-undersea"),
    ("FCC(2024), FCC 24-119, 각주 60~61", "https://docs.fcc.gov/public/attachments/FCC-24-119A1.pdf"),
    ("FCC, SCL-00300NS(HKA) 공고", "https://docs.fcc.gov/public/attachments/DOC-369910A1.pdf"),
    ("岩田(2026), 米中直接接続海底ケーブルに対する米国の拒否判断, 海上自衛隊幹部学校 コラム 288", ""),
    ("Reuters(2023.3.24), U.S. and China wage war beneath the waves – over internet cables", "https://www.reuters.com/investigates/special-report/us-china-tech-cables"),
    ("Washington Post(2024.10.3), Rising tension in South China Sea disrupts Asia's subsea cable system", "https://www.washingtonpost.com/world/2024/10/03/south-china-sea-underwater-cables"),
    ("Terabit Consulting(2013), Submarine Telecoms Industry Report, pp.53~54(ASSC-1)", "https://mpaforum.org.za/wp-content/uploads/2016/08/2013-submarine-cable-market-industry-report.pdf"),
    ("interest.co.nz, Fears of Chinese spying sunk Pacific Fibre", "https://www.interest.co.nz/business/60485/kiwi-pacific-fibre-cable-project-sunk-us-fears-about-chinese-investment-espionage-it"),
    ("UNESCAP(2020), MYTHIC 개통 기록 p.31", "https://www.unescap.org/sites/default/files/AP-IS_NIA_CLMV_IXP_ids.pdf"),
    ("설계 용량: submarinenetworks.com 케이블별 페이지, FCC 허가 문서, 운영사 발표(케이블별 링크는 subsea_pacific.json)", ""),
    ("소유사 본사 국적: GLEIF LEI 레코드, 회사 공식 사이트와 공시(회사별 링크는 subsea_uscn.json)", "https://api.gleif.org/"),
    ("공급사 국적: 공급사 공식 발표(케이블별 링크는 subsea_uscn.json)", ""),
    ("FCC CSRIC IV Working Group 8(2014.12), Final Report 1, p.18", "https://transition.fcc.gov/pshs/advisory/csric4/CSRIC_IV_WG8_Report1_3Dec2014.pdf"),
    ("Flanders Marine Institute(2018), IHO Sea Areas v3, Marine Regions, doi:10.14284/323", "https://doi.org/10.14284/323"),
    ("Natural Earth 1:50m, 1:110m land(공공 저작물)", "https://www.naturalearthdata.com/"),
    ("Hafner-Burton, Kahler, Montgomery(2009), Network Analysis for International Relations, International Organization 63(3)", ""),
]

# ---------------- 패널 4 영-미 ----------------
TEXT_U = {'제목': '해저케이블 네트워크의 중심 이동',
 '태그': ['해저케이블 패권의 이행', '착지 통제의 전략화', '중개 중심의 이동'],
 '요약': '해저케이블망의 중심은 영국에서 미국으로 한 번에 넘어가지 않았다. 미국은 1910~1930년 중개 중심성과 1960년대 운영사 비중에서 영국을 잠시 앞섰다가 다시 내줬고, 제조사 비중은 1990년대, 착지 비중과 중개 중심성은 2000년대, 운영사 비중은 2010년대부터 계속 앞선다. 케이블 수로 본 주권국 망에서 두 나라는 동축 전화 케이블 시대(1956~1987년)부터 같은 군집으로 묶였다.',
 '1 제목': '1850년 이후 주권국 간 해저케이블 망',
 '1 설명': '영국과 미국은 전신 케이블 시대에 서로 다른 군집에 속했고, 동축 전화 케이블 시대부터 같은 군집으로 묶였다. 1850~1955년 전신 케이블 217건에서 미국은 스페인, 포르투갈과 군집을 이뤘고 영국과 직접 이어진 케이블은 12건이었다. 1956~1987년 동축 케이블 51건과 1988~2026년 광케이블 174건에서는 두 나라가 같은 군집에 속하며, 연결 강도는 전신 시대 영국 160, 미국 27에서 광케이블 시대 영국 122, 미국 113으로 좁혀졌다.',
 '1B 설명': '케이블 길이로 재면 미국은 동축 전화 케이블 시대부터 연결 강도 1위이고, 광케이블 시대에는 영국과 다른 군집으로 갈라진다. 미국의 연결 길이는 1956~1987년 영국의 1.4배, 1988~2026년 2.0배다. 광케이블 시대 미국은 일본, 중국, 싱가포르와, 영국은 프랑스, 네덜란드, 독일, 덴마크와 군집을 이룬다.',
 '2 제목': '사라진 연결',
 '2-1 제목': '해저케이블 망에 나타난 사라진 연결',
 '2-1 설명': '1850~1955년 영국 또는 미국이 관련된 계획 중 망에서 사라진 연결은 4건이며, 이 중 2건은 안보 사유로 경로가 바뀌었다. 1894년 영국 태평양 케이블은 영국령에만 착지해야 한다는 캐나다 보조금 조건과 미국 동의 없이는 하와이 섬을 조차할 수 없는 조약 때문에 하와이 대신 영국령 Fanning 섬을 거쳤다. 1903년 부설된 독일 대서양 케이블의 뉴욕 단은 1917년 영국령 Halifax로 돌려졌다.',
 '3 제목': '1850년 이후 해저케이블망의 중심 이동',
 '3-1 제목': '신규 케이블의 영국 대 미국 비중', '3-1 설명': '제조사 비중은 1990년대, 운영사 비중은 2010년대부터 미국이 영국을 앞선다. 1870년대 영국은 신규 케이블 운영의 81%, 제조의 100%를 차지했다. 미국 운영사 비중은 1960년대 31%로 영국(21%)을 한 차례 앞섰으나 1970~2000년대에는 영국이 다시 앞섰고, 2020년대에는 미국 23%, 영국 3%다. 제조사 비중은 1990년대 미국 16%, 영국 12%로 뒤집혔다.',
 '3-2 제목': '주권국 간 중개 중심성', '3-2 설명': '미국은 1910~1930년 처음 중개 1위에 올랐다가 영국에 다시 내줬고, 2000년 이후 1위를 유지하고 있다. 영국의 중개 중심성은 1990년 0.48에서 2025년 0.19로 낮아졌고, 같은 기간 미국은 0.29에서 0.27로 큰 변화가 없다. 따라서 2000년 이후 미국의 1위는 영국의 하락에서 비롯됐다.',
 '3-3 제목': '신규 국제 케이블의 해역 구성',
 '3-3 설명': '태평양의 신규 국제 케이블은 2000년대부터 대서양보다 계속 많았고, 대양횡단 케이블은 2020년대에 1960년대 이후 처음으로 태평양이 대서양을 앞섰다. 신규 국제 케이블은 2000년대 태평양 36건, 대서양 21건이었고, 대양횡단 케이블은 2020년대 태평양 17건, 대서양 11건이다.',
 '3-4 제목': '최근 30년 부설 케이블망',
 '3-4 설명': '연결 국가와 지역 수 1위는 1966~1995년 부설분부터 영국에서 미국으로 바뀌었다. 1881~1910년 부설분에서는 영국이 13곳, 미국이 8곳과 연결되었으며, 1966~1995년 부설분에서는 미국 17곳, 영국 14곳, 1996~2025년 부설분에서는 미국 38곳, 영국 17곳이다.',
 '기준 10': '중심 이동 분석은 Bill Glover의 Cable Timeline(atlantic-cable.com, 2026년 12월 수집)에서 수리 기록을 뺀 2,095건 중 둘 이상의 국가와 지역에 착지하거나 대양을 횡단하는 구간 1,243건을 대상으로 했다. 실패하거나 국내 수역에 놓인 구간은 제외했고, 여러 구간으로 된 시스템은 연표에 적힌 구간별로 셌다.', '기준 11': '착지 지역, 부설 당시 주권국, 해역은 AI로 코딩한 뒤 주요 케이블을 표본 점검했고, 제조사 국적은 제조사명 규칙으로 분류했다. 부설 당시 주권국은 ICOW 식민지 자료와 미 국무부 해외 영토 목록으로 대조해 해외 영토 착지 179건을 주권국으로 고쳤고, 점령지와 조차지는 실제 통치국(관타나모는 미국)에 넣었다. 자치령은 1931년 웨스트민스터 헌장 전까지 영국에 포함해 ICOW와 약 26건이 다르다. 운영사와 제조사가 여러 나라면 케이블 1건을 국가 수로 나눠 배분했다.', '기준 12': '1970년 이후 운영사 633건은 Glover 연표의 회사 칸을 다시 읽어 회사별 본사 소재국(GLEIF 법인 등기, 회사 공식 자료, 공시)으로 코딩했다. 버뮤다 같은 해외 영토 등기는 주권국에 넣었고, 국적을 확인하지 못한 회사 몫(2000년대 이후 15~25%)은 분모에 남겼다.', '기준 13': '연표에 해체 연도가 없어 중개 중심성과 지도는 최근 30년 부설분으로 망을 구성했고, 20년과 40년 기준을 함께 계산했다. 중개 중심성은 주권국 단위 매개 중심성을 정규화한 값이다. Pike(2022)의 표 3.2와 3.3은 길이와 건수를 함께 쓴 비중이므로 수준은 다르고 방향만 비교했다. 1930~1950년대는 10년당 21~32건으로 표본이 적다.', '기준 14': '주권국 망 그림의 노드는 1850~2026년 둘 이상의 주권국에 걸친 케이블 수 상위 12개국이고, 시기는 기술 세대에 따라 TAT-1(1956년, 첫 대서양 전화 케이블)과 TAT-8(1988년, 첫 대서양 광케이블)로 나눴다. A는 두 나라에 함께 착지한 케이블 수, B는 Glover 연표의 케이블 길이(해리)를 선의 값으로 썼고, B는 길이 미상 케이블을 뺐다(시기 1은 217건 중 136건). 군집과 배치 방식은 미-중 패널과 같다.', '기준 15': '사라진 연결은 영국 또는 미국이 관련된 계획(정부 허가 신청, 양허, 계약, 의회 법안, 정부 간 공식 제안) 중 취소, 착지 거부, 경로 변경, 2년 이상 지연된 7건을 학술 문헌과 FRUS 등 1차 문서로 확인했다. 망 위에는 취소와 끝내 허가되지 않은 착지 거부는 계획된 모든 국가 쌍을, 경로 변경은 빠진 국가가 낀 쌍만 그렸고, 지연과 뒤에 허가된 착지 거부는 그리지 않았다. 당시 독립국이던 하와이와 사모아, 브라질은 바깥 노드로 더했다.'}

SOURCES_U = [
    ("Glover, B., Cable Timeline: 1850-2024, atlantic-cable.com(2026.12 수집)", "https://atlantic-cable.com/Cables/CableTimeLine/index.htm"),
    ("Pike, S. W.(2022), Great Power Communications: Undersea Cables and the Politics of Global Networking, UCLA 박사학위논문, 표 3.2, 3.3(pp.64~65)", "https://escholarship.org/uc/item/2wc2x25c"),
    ("Headrick, D. R.(1991), The Invisible Weapon: Telecommunications and International Politics, 1851-1945, Oxford University Press", "https://archive.org/details/invisibleweapont0000head"),
    ("FRUS 1894, Appendix II, Documents 507, 511", "https://history.state.gov/historicaldocuments/frus1894app2"),
    ("FRUS 1919, Paris Peace Conference, Vol. IV, Document 27", "https://history.state.gov/historicaldocuments/frus1919Parisv04/d27"),
    ("FRUS 1920, Vol. II, Document 572", "https://history.state.gov/historicaldocuments/frus1920v02/d572"),
    ("FRUS 1921, Vol. I, Document 764", "https://history.state.gov/historicaldocuments/frus1921v01/d764"),
    ("Richeson, D. R.(1972), Sandford Fleming and the Establishment of a Pacific Cable, University of Alberta 박사학위논문", "https://archive.org/details/Richeson1972"),
    ("소유사 본사 국적(1970년 이후): GLEIF LEI 레코드, 회사 공식 사이트와 공시", "https://api.gleif.org/"),
    ("Glover, B., Atlantic Cables: 1856-2024(TAT-8 1988년 행)", "https://atlantic-cable.com/Cables/CableTimeLine/atlantic.htm"),
    ("atlantic-cable.com, 1956 TAT-1", "https://atlantic-cable.com/Cables/1956TAT-1/index.htm"),
    ("Hensel, P. R., ICOW Colonial History Data Set v1.1", "http://www.paulhensel.org/icowcol.html"),
    ("U.S. Department of State, Dependencies and Areas of Special Sovereignty(2026.3.31)", "https://www.state.gov/dependencies-and-areas-of-special-sovereignty/"),
    ("Natural Earth 1:50m, 1:110m land(공공 저작물)", "https://www.naturalearthdata.com/"),
    ("Hafner-Burton, Kahler, Montgomery(2009), Network Analysis for International Relations, International Organization 63(3)", ""),
]

STYLE = """<style>
.sc-fig svg { display: block; width: 100%; height: auto; }
.sc-p { margin: 14px 0 0; line-height: 1.8; }
.sc-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.sc-sub { margin: 34px 0 8px; }
.sc-src p { margin: 0 0 8px; line-height: 1.7; }
#sc-tab td { white-space: nowrap; }
#uc-tab td { vertical-align: top; }
#uc-tab td.w { min-width: 22em; }
.sc-ab > input { position: absolute; opacity: 0; pointer-events: none; }
.sc-ab > label { display: inline-block; margin: 0 8px 16px 0; padding: 6px 18px; border: 1px solid var(--line-strong); border-radius: 999px; color: var(--ink-2); cursor: pointer; }
.sc-ab > input:checked + label { background: var(--title); border-color: var(--title); color: #05070a; }
.sc-ab > input:focus-visible + label { outline: 2px solid var(--ink-2); outline-offset: 2px; }
/* 망 그림(가로 세 시기) 패널만 본문 폭보다 넓게 화면 폭에 맞춘다 */
.sc-wide .wrap { max-width: min(2100px, calc(100vw - 32px)); }
.sc-ab .sc-va { display: none; }
#pac-a:checked ~ .sc-vb, #uk-b:checked ~ .sc-vb { display: none; }
#pac-a:checked ~ .sc-va, #uk-b:checked ~ .sc-va { display: block; }
</style>"""


def _panel(title: str, inner: str, cls: str = "") -> str:
    return ('<section class="section' + (' ' + cls if cls else '') + '"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">' + inner + "</div></div></div></section>")


def _p(s: str) -> str:
    return '<p class="sc-p">' + html.escape(s) + "</p>" if s else ""


def _sub(title: str, svg: str, text: str) -> str:
    return f'<h3 class="sc-sub">{html.escape(title)}</h3><div class="sc-fig">{svg}</div>' + _p(text)


def _hero(panel: str, T: dict) -> str:
    return (f'<span class="eyebrow">Panel {panel}</span><h1>{html.escape(T["제목"])}</h1><p class="sc-tags">'
            + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + '</p>')


def _srcs(rows) -> str:
    return "".join("<p>" + (f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' if u else html.escape(s)) + "</p>" for s, u in rows)


def _crit(T: dict, keys) -> str:
    return "".join("<p>" + html.escape(T[k]) + "</p>" for k in keys if T.get(k))


def lead_marks(rows: list, W: int, a: str = "u", b: str = "g", who: str = "미국") -> tuple:
    """W년 창에서 a 가 b 보다 큰 연속 구간을 그림 표시로 만든다(값에서 계산, 손으로 적지 않음)."""
    s = sorted((q for q in rows if q["W"] == W), key=lambda q: q["y"])
    runs, cur = [], None
    for q in s:
        if q[a] > q[b]:
            cur = [q["y"], q["y"]] if cur is None else [cur[0], q["y"]]
        elif cur:
            runs.append(cur); cur = None
    if cur:
        runs.append(cur + ["open"])
    out = []
    for r in runs:
        if r[0] == r[1] and len(r) == 2:
            continue   # 한 시점만 앞선 경우는 표시하지 않는다
        out.append((r[0], f"{who} 1위 {r[0]}~" + ("" if len(r) == 3 else str(r[1]))))
    return tuple(out)


def _page_c(out: Path) -> dict | None:
    if not (pac.SEED.is_file() and gh.SEED.is_file()):
        return None
    pdata = pac.load()
    built = pac.build(pdata)
    d = gh.load()
    (out / "subsea_pacific.json").write_text(json.dumps(pdata, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "subsea_ghost.json").write_text(json.dumps({k: v for k, v in d.items() if k != "map"}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT_C
    # 망 그림: 화면 이름 A = 케이블 수(기본, TeleGeography 단일 출처, 79건 전부), B = 설계 용량(보조). 2026-12-18 이름 교체.
    # 코드의 fig_a/pac-a 는 설계 용량, fig_b/pac-b 는 케이블 수 그대로다.
    pdata_b = pac.count_version(pdata)
    fig_a = '<div class="sc-fig">' + pac.svg(pdata, standalone=False, built=built) + "</div>" + _p(T["1 설명"])
    fig_b = '<div class="sc-fig">' + pac.svg(pdata_b, standalone=False, built=pac.build(pdata_b)) + "</div>" + _p(T["1B 설명"])
    sec1 = _panel(T["1 제목"], _p(T["요약"]) + '<div class="sc-ab"' + (' style="margin-top:18px"' if T["요약"] else '') + '>'
                  '<input type="radio" name="pac" id="pac-b" checked><label for="pac-b">A 케이블 수</label>'
                  '<input type="radio" name="pac" id="pac-a"><label for="pac-a">B 설계 용량(보조)</label>'
                  f'<div class="sc-va">{fig_a}</div><div class="sc-vb">{fig_b}</div></div>', "sc-wide")
    figs = [("2-1", gh.fig_net(pac, pdata, built, d)), ("2-4", gh.fig_map(d)), ("2-5", gh.fig_detour(d))]
    sec2 = _panel(T["2 제목"], "".join(_sub(T[k + " 제목"], svg, T[k + " 설명"]) for k, svg in figs))
    sec_u = ""
    if uc.SEED.is_file() and hi.SEED.is_file():
        u = uc.load()
        land = hi.load()["land"]
        (out / "subsea_uscn.json").write_text(json.dumps({k: u[k] for k in ("as_of", "scope", "sources", "groups", "sup_iso", "owner_iso", "owner_src", "cables", "dec", "cent")},
                                                         ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        figs = [("3-1", uc.fig_shares(u)), ("3-2", uc.fig_cent(u)), ("3-3", uc.fig_basin(u)), ("3-4", uc.fig_maps(u, land))]
        sec_u = _panel(T["3 제목"], "".join(_sub(T[k + " 제목"], svg, T[k + " 설명"]) for k, svg in figs))
    rows = ""
    for e in sorted(d["events"], key=lambda e: (e["cohort"], e["first"])):
        now = "" if e["rfs"] is None else str(e["rfs"]) + (" 예정" if e["status"] == "미완공" else "")
        src = f'<a href="{html.escape(e["reason_src"])}" target="_blank" rel="noopener">출처</a>' if e.get("reason_src", "").startswith("http") else ""
        rows += (f'<tr><td>{html.escape(e["short"])}</td><td>{html.escape(e["first"])}</td><td>{e["y0"]}</td><td>{now}</td>'
                 f'<td>{html.escape(e["fate"])}</td><td>{"중국 포함" if e["cn"] else ""}</td><td>{html.escape(e.get("reason", ""))} {src}</td></tr>')
    table = ('<div class="tablebox"><table id="sc-tab"><thead><tr><th>케이블</th><th>지도 첫 등재</th><th>처음 예정</th><th>실제 개통</th>'
             '<th>결과</th><th>계획</th><th>사유</th></tr></thead><tbody>' + rows + "</tbody></table></div>")
    crit = _crit(T, [f"기준 {i}" for i in range(1, 14)])
    sec3 = _panel("기준과 출처", f'<details><summary>기준</summary><div class="sc-src" style="margin-top:8px">{crit}</div></details>'
                  f'<details style="margin-top:10px"><summary>케이블 {len(d["events"])}건</summary>{table}</details>'
                  f'<details style="margin-top:10px"><summary>출처</summary><div class="sc-src" style="margin-top:8px">{_srcs(SOURCES_C)}</div></details>')
    print(f"[subsea_site] 미-중: 계획 {len(d['events'])}건, 망 케이블 {len(pdata['cables'])}건")
    return {"file": "subsea.html", "panel": "3", "title": "해저케이블 미-중 · SKL", "hero": _hero("3", T), "head": "\n" + STYLE,
            "body": sec1 + sec2 + sec_u + sec3, "current": "subsea.html", "asof": d["as_of"]}


def _landings(xs: list) -> str:
    return ", ".join(x["place"] for x in xs) if isinstance(xs, list) else str(xs or "")


def _page_u(out: Path) -> dict | None:
    if not (hi.SEED.is_file() and UKUS_GHOST.is_file()):
        return None
    hd = hi.load()
    g = json.loads(UKUS_GHOST.read_text(encoding="utf-8"))
    (out / "subsea_history.json").write_text(json.dumps({k: hd[k] for k in ("as_of", "source", "n", "dec", "cables")}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "subsea_ukus_ghost.json").write_text(json.dumps(g, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT_U
    pa = hi.pac_data(hd, "count")
    ba = pac.build(pa)
    pb = hi.pac_data(hd, "length")
    fig_a = '<div class="sc-fig">' + pac.svg(pa, standalone=False, built=ba) + "</div>" + _p(T["1 설명"])
    fig_b = '<div class="sc-fig">' + pac.svg(pb, standalone=False, built=pac.build(pb)) + "</div>" + _p(T["1B 설명"])
    sec1 = _panel(T["1 제목"], _p(T["요약"]) + '<div class="sc-ab"' + (' style="margin-top:18px"' if T["요약"] else '') + '>'
                  '<input type="radio" name="uk" id="uk-a" checked><label for="uk-a">A 케이블 수</label>'
                  '<input type="radio" name="uk" id="uk-b"><label for="uk-b">B 케이블 길이(보조)</label>'
                  f'<div class="sc-va">{fig_b}</div><div class="sc-vb">{fig_a}</div></div>', "sc-wide")
    sec2 = _panel(T["2 제목"], _sub(T["2-1 제목"], hi.fig_ghost(pac, pa, ba, g), T["2-1 설명"]))
    figs = [("3-1", hi.fig_shares(hd)), ("3-2", hi.fig_cent(hd, marks=lead_marks(hd["cent"], 30))), ("3-3", hi.fig_basin(hd)), ("3-4", hi.fig_maps(hd))]
    sec3 = _panel(T["3 제목"], "".join(_sub(T[k + " 제목"], svg, T[k + " 설명"]) for k, svg in figs))
    rows = ""
    for c in sorted(g["cases"], key=lambda c: str(c["plan_year"])):
        seen = {}
        for q in c["quote"]:
            if str(q.get("url", "")).startswith("http"):
                seen.setdefault(q["source"], q["url"])
        src = "<br>".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' for s, u in seen.items())
        rows += (f'<tr><td>{html.escape(c["name"])}</td><td>{html.escape(str(c["plan_year"]))}</td><td>{html.escape(_landings(c["planned_landings"]))}</td>'
                 f'<td>{html.escape(c["outcome"])}</td><td>{html.escape(str(c.get("actual_year") or ""))}</td><td>{html.escape(c["reason_class"])}</td>'
                 f'<td class="w">{html.escape(c["reason_ko"])}</td><td class="w">{src}</td></tr>')
    table = ('<div class="tablebox"><table id="uc-tab"><thead><tr><th>계획</th><th>계획 연도</th><th>계획 착지</th><th>결과</th><th>결과 연도</th>'
             '<th>사유 분류</th><th>사유</th><th>출처</th></tr></thead><tbody>' + rows + "</tbody></table></div>")
    crit = _crit(T, [f"기준 {i}" for i in range(10, 16)])
    sec4 = _panel("기준과 출처", f'<details><summary>기준</summary><div class="sc-src" style="margin-top:8px">{crit}</div></details>'
                  f'<details style="margin-top:10px"><summary>사라진 연결 사례 {len(g["cases"])}건</summary>{table}</details>'
                  f'<details style="margin-top:10px"><summary>출처</summary><div class="sc-src" style="margin-top:8px">{_srcs(SOURCES_U)}</div></details>')
    print(f"[subsea_site] 영-미: 구간 {hd['n']}건, 사라진 연결 사례 {len(g['cases'])}건")
    return {"file": "subsea_ukus.html", "panel": "4", "title": "해저케이블 영-미 · SKL", "hero": _hero("4", T), "head": "\n" + STYLE,
            "body": sec1 + sec2 + sec3 + sec4, "current": "subsea_ukus.html", "asof": hd["as_of"]}


def build(out: Path) -> list[dict]:
    return [s for s in (_page_c(out), _page_u(out)) if s]
