# -*- coding: utf-8 -*-
"""The communities of the Chinese Autonomous Orthodox Church.

The Church of China has had no bishop since 1962 and its eparchies of Beijing
and Shanghai stand vacant. What it has are congregations, and those are what a
reader can be sent to. So these rows are communities rather than dioceses: a
church, the city it stands in, and where it is written about.

The Church of China does not publish a roster. The Moscow Patriarchate
identifies the Harbin, Labdarin, Urumqi and Yining churches. Current
research confirms those as recognized operating religious centers.
The historic church in Tacheng and the museum at Enhe do not have
sufficient evidence of a current local worship venue.

Beijing and Shanghai receive pastoral care directly from the Moscow
Patriarchate. They are recorded with the other direct Moscow parishes.
"""

READ = "2026-09-14"

# The Department for External Church Relations of the Moscow Patriarchate.
# What a community is and whose it is comes from here.
HARBIN_MP = "https://mospat.ru/en/news/52733/"
PILGRIMS = "https://mospat.ru/en/news/51616/"
LABDARIN_MP = "https://mospat.ru/en/news/50408/"

# Orthodoxy in China. A general source. The address comes from it, and so does
# each church's name in Chinese: the Moscow Patriarchate, which is what
# establishes that these two communities exist, writes about them in Russian
# and in English and never in the language they stand in. A name is of the
# same kind as a street here - it is how a reader finds the door, not a claim
# about whose the community is - so it is taken from this page and cited to
# it, and nothing about either row's standing rests on it.
#
# The Church itself has no name here in its own language for the same reason
# it has almost nothing else: it publishes nothing of its own. What stands in
# Chinese on this page is a fellowship's wording, not the Church's, so the
# Church's row carries none rather than one borrowed from a stranger.
HARBIN_CN = "https://www.orthodox.cn/contemporary/harbin/pokrov_cn.htm"
LABDARIN_CN = "https://www.orthodox.cn/contemporary/neimenggu/eerguna_cn.htm"

ROWS = [
 dict(id="cn-harbin", parent="china",
      name="Church of the Intercession in Harbin",
      local=u"\u54c8\u5c14\u6ee8\u5723\u6bcd\u5e21\u5e6a\uff08\u5b88\u62a4\uff09\u5802",
      seat="Harbin", country="CN",
      address=[u"\u5357\u5c97\u533a\u4e1c\u5927\u76f4\u8857266\u53f7"],
      site_of="russia",
      founded=u"始建于1922年。",
      sources=[HARBIN_MP, PILGRIMS, HARBIN_CN]),

 dict(id="cn-labdarin", parent="china",
      name="Church of St Innocent of Irkutsk in Labdarin",
      local=u"\u989d\u5c14\u53e4\u7eb3\u5723\u82f1\u8bfa\u80af\u63d0\u4e59\u5802",
      seat="Labdarin", country="CN",
      address=['内蒙古自治区呼伦贝尔市额尔古纳市哈撒尔路2号'],
      checked="2026-12-16",
      site_of="russia",
      founded=[u"由政府建于1999年，这座教堂位于中国 内蒙古自治区 呼伦贝尔市 额尔古纳（拉布达林）。",
               u"原圣英诺肯提乙堂 被毁于1967年文化大革命中。"],
      sources=['https://mospat.ru/en/news/50408/',
 'https://www.orthodox.cn/contemporary/neimenggu/eerguna_cn.htm',
 'https://www.amap.com/place/B0FFFR0HDP']),
]

ROWS.extend([{'id': 'cn-urumqi-st-nicholas',
  'parent': 'china',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Church of Saint Nicholas in Urumqi',
  'local': '乌鲁木齐市东正教堂',
  'seat': 'Urumqi',
  'country': 'CN',
  'dedication': 'Saint Nicholas',
  'address': ['新疆维吾尔自治区乌鲁木齐市天山区新东路90号'],
  'sources': ['https://mospat.ru/ru/news/55887/',
              'https://journals.rcsi.science/2713-3125/article/view/305659',
              'https://www.amap.com/place/B03DF02F38'],
  'checked': '2026-12-16',
  'site_of': 'russia'},
 {'id': 'cn-yining-st-nicholas',
  'parent': 'china',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Church of Saint Nicholas in Yining (Ghulja)',
  'local': '伊宁市尼古拉东正教堂',
  'seat': 'Yining',
  'country': 'CN',
  'dedication': 'Saint Nicholas',
  'address': ['新疆维吾尔自治区伊犁哈萨克自治州伊宁市六星街黎光街四巷'],
  'sources': ['https://mospat.ru/ru/news/55887/',
              'https://journals.rcsi.science/2713-3125/article/view/305659',
              'https://www.xjyl.gov.cn/xjylz/c112874/202407/de55c45ba97a4afbbfc67c18c6272ecf.shtml'],
  'checked': '2026-12-16',
  'site_of': 'russia'}])
