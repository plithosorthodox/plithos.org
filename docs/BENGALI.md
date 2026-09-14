# Bengali: the register, settled before the writing starts

> **This language is finished, and the commands below are historical.**
> Vocabulary, interface, lives and calendar entries are all complete here as of
> 11 September 2026. Any batch command in this file refers to `tools/loop.py`
> or `tools/next_job.py`, which have been deleted along with the job queue; do
> not try to run one, and do not read an instruction here as work waiting to be
> done. What survives below is the editorial authority for this language - how
> it names a rank, spells a place, punctuates a sentence - and that is still
> binding on anyone who changes a word of it.

Bengali is the first of the three saint kinds this site has ever written in
Bengali: no vocabulary, no lives, no calendar entries. What it does have is
four bodies of published Bengali, and every rule below is read off them with
the count given, so that a later reader can check the arithmetic instead of
taking the ruling on trust. Nothing here is settled by ear.

| file | what it settles | size |
|---|---|---|
| `data/prayers-i18n.v2.bn.json` | the liturgical register and the divine names | 175,240 characters |
| `data/saint-names.v1.bn.json` | 1,528 commemorations - every rank word and the word order | |
| `data/glossary-i18n.v1.bn.json` | 177 ecclesiastical terms, defined | |
| `data/saint-info.v1.bn.json` | 119 calendar entries in modern prose | |

**Where they disagree the prayers win**, because they are the Church's own
books. They are silent about ranks, since a prayer names no saint by his
order, and there the names table decides: it is the largest body, it is
specifically about how a saint is named, and this vocabulary stands beside it
on the same card.

## The two hazards

Bengali Christian vocabulary is overwhelmingly Protestant and Roman Catholic,
and a dictionary or a concordance hands it over fluently. That is the first
hazard and it is the ordinary one.

The second is particular to Bengali. The language draws its high register from
Sanskrit, and a word can be exact and still carry a settled Hindu sense that
makes it wrong in a Christian index. **সাধু** is the clearest case: it is
good Bengali for a holy man, it is what a dictionary offers for *saint*, and
it is what a Bengali reader hears as a Hindu ascetic. The prayers write
**সন্ত** 36 times against 13, and the names table writes সন্ত 389 times and
সাধু not once. The count decides, and it decides the same way twice.

## The divine names

Counted in the prayers alone, which are the authority.

| | Bengali | count | the form not used |
|---|---|---|---|
| God | ঈশ্বর | 411 | পরমেশ্বর 1, খোদা 0 |
| the Lord | প্রভু | 554 | |
| Jesus | যীশু | 86 | ঈসা 0 |
| Christ | খ্রীষ্ট | 147 | খ্রিস্ট 0 |
| the Holy Spirit | পবিত্র আত্মা | 62 | |
| the Mother of God | ঈশ্বরের মাতা | 18 | |
| Amen | আমেন | 127 | আমীন 0 |
| saint | সন্ত | 36 | সাধু 13 |

**খ্রীষ্ট and not খ্রিস্ট.** Both spellings are in use in Bengali Christian
printing; this site has settled on the first, 147 to nothing, and a single
খ্রিস্ট in this table would be a second usage rather than a variant.

**The Theotokos.** The prayers say ঈশ্বরের মাতা and the names table writes the
compound **ঈশ্বরমাতা** 36 times in the genitive. They are the same word and
the difference is grammatical: the phrase standing alone is ঈশ্বরের মাতা, and
before another noun it is ঈশ্বরমাতার - ঈশ্বরমাতার আইকন, the icon of the
Mother of God. The glossary's থেওতোকোস is left where it is, in the glossary,
explaining the Greek word; it does not stand in a saint's name.

## Which register

**Cholit-bhasha**, the modern standard, in the elevated tone the prayers keep.
This is a count and not a preference: across the hundred prayers the sadhu
forms do not appear at all.

    থেকে 333    হইতে 0
    করে  396    করিয়া 0
    তাঁর 116    তাঁহার 0

God and the saints are addressed as **তুমি** - তোমার 1006 against আপনার 102 -
which is the liturgical second person and not familiarity. The vocabulary is
not addressed to anyone, so the question rarely arises in it; where a phrase
does address the saint, তুমি is what the prayers use.

Tatsama vocabulary is used where the Church already uses it - অলৌকিককর্মী,
স্বীকারকারী, ধ্বংসাবশেষ - and is not reached for beyond that. A phrase in this
table stands under a life written in the same modern Bengali, and a Sanskritic
label over a modern paragraph reads as a quotation.

## How a saint's name is written

Read off the 1,528 commemorations, which have already done this work.

**The scriptural saints take the Bengali biblical forms**, which are what
Bengali Christians of every confession read:

    যোহন 46 (against জন 16)    পৌল 14        পিতর 8
    স্তেফান 8                   মীখায়েল 7     মরিয়ম

**The saints of the later Church are transcribed as the names table already
transcribes them**, which is through the shape English gives the name rather
than through the Greek: নিকোলাস, জর্জ, গ্রেগরি, বেসিল (12 against বাসিল 4).
This is not what Georgian or Japanese do, and it is stated plainly here rather
than corrected: there is no printed Bengali Orthodox synaxarion to override the
table with, the table is the largest body of Bengali hagiographical naming that
exists on this site, and a vocabulary that spelled the same saint one way while
the card beside it spelled him another would be a defect a reader sees at once.
Where the table has a saint, its spelling stands.

Bengali script throughout. No Latin letters inside a Bengali phrase, no Devanagari,
European digits as the rest of the site uses, hyphens rather than dashes, and
straight quotes.

## The honorific is the rank

সন্ত is not the answer to every saint. The table below is what the
commemorations already print, with their counts.

| the order | Bengali | in the names table |
|---|---|---|
| saint | সন্ত | 389 |
| monastic, venerable | শ্রদ্ধেয় | 354 |
| martyr | শহীদ | 467 |
| great-martyr | মহান শহীদ | 25 |
| hieromartyr | যাজক-শহীদ | 87 |
| virgin martyr | কুমারী শহীদ | 23 |
| monastic martyr | সন্ন্যাসী শহীদ | |
| new martyr | নতুন শহীদ | |
| passion-bearer | ক্লেশভোগী | |
| confessor | স্বীকারকারী | 28 |
| prophet | ভাববাদী | 31 |
| apostle | প্রেরিত | 70 |
| of the Seventy | সত্তরজনের | 39 |
| equal-to-the-apostles | প্রেরিততুল্য | 9 / প্রেরিতদের সমতুল্য 8 |
| righteous | ধার্মিক | 34 |
| blessed | ধন্য | 20 |
| fool-for-Christ | খ্রীষ্টের জন্য মূর্খ | 14 |
| wonderworker | অলৌকিককর্মী | 62 |
| unmercenary | নিঃস্বার্থ চিকিৎসক | |
| enlightener | আলোকদাতা | |
| virgin | কুমারী | 29 |
| bishop | বিশপ | 160 |
| archbishop | আর্চবিশপ | 49 |
| metropolitan | মেট্রোপলিটন | 18 |
| patriarch | প্যাট্রিয়ার্ক | 27 |
| priest | যাজক | 103 |
| deacon | ডিকন | |
| abbot, igumen | মঠাধ্যক্ষ | 93 |
| archimandrite | আর্কিমান্ড্রাইট | 6 |
| monk | সন্ন্যাসী | 35 |
| nun | সন্ন্যাসিনী | 3 |
| hermit, recluse | নির্জনবাসী | |
| stylite | স্তম্ভবাসী | |
| prince | রাজকুমার | |
| king, emperor | রাজা, সম্রাট | |

**প্রেরিততুল্য for equal-to-the-apostles**, nine against eight, because the
compound is the shorter of the two and these are labels standing in a column.

**বিশপ, আর্চবিশপ, প্যাট্রিয়ার্ক and মেট্রোপলিটন** are the table's words for the
offices, and they are kept although the glossary defines the same offices as
ধর্মাধ্যক্ষ, পিতৃপ্রধান and মিত্রোপলিত. The glossary is explaining the words to
a reader; the names table is naming saints, which is what this vocabulary does,
and the two hundred and fifty-four instances there are the usage.

**A monastic is শ্রদ্ধেয়, not merely সন্ত.** This is the distinction English
does not make and the one most often lost. The names table gives it to the
monastic saints 354 times, and `tools/check_register.py --lang bn` asserts it
and nothing else. Bengali lets সন্ত stand before a bare name, as Greek and
Georgian let their word stand, so `strict` is False.

## Word order

Bengali builds the noun phrase head-last and puts the place first, in the
genitive, where English puts it last in a prepositional phrase. The names table
already does this and it is the thing a rendering gives itself away by:

    Saint Nicholas the Wonderworker, Archbishop of Myra in Lycia
      লিসিয়ার মীরার সন্ত অলৌকিককর্মী নিকোলাস, আর্চবিশপ

    Venerable Sergius of Radonezh
      রাদোনেজের শ্রদ্ধেয় সের্গিয়ুস

    of the Kyiv Caves
      কিয়েভ গুহার

An entry that keeps the English order - the rank, then a Bengali rendering of
"of X" trailing behind it - is legible and immediately foreign, which is the
whole defect this register exists to prevent.

## The fields, and what each one is

The queue is alphabetical by the English phrase and mixes the fields together,
so knowing which field a phrase came from settles most of the questions about
how to render it.

| field | count | what it is | how Bengali takes it |
|---|---|---|---|
| patronCauses | 2,622 | what is asked of him | a noun phrase: রোগী ও দরিদ্রদের জন্য |
| patronWork | 1,572 | whom he is asked for | likewise |
| related | 1,476 | the kindred commemoration | a name and its apposition |
| icon | 1,407 | how he is written in an icon | a full descriptive sentence, ending in a stop |
| titles | 980 | how else the saint is named | ইফিষের বিশপ, স্বীকারকারী |
| relics | 749 | where the relics rest | a full sentence, as the English is |
| place, origin, region, country | 1,207 | town, then the land it stood in | received form, comma as in the English |
| patronPlaces | 537 | the town a saint is patron of | the bare place name |
| rank, state, type | 208 | his order and his standing | a noun phrase |
| canonizedBy | 145 | who glorified him and when | a clause |
| baptismalName | 101 | the name before tonsure | the Bengali form of the name |
| era | 27 | the century | চতুর্থ শতাব্দী |

The icon lines are the long ones and they are sentences: they end with the
Bengali full stop, the দাঁড়ি **।**, as the prayers do. The noun phrases - the
places, the patronages, the titles - are not sentences and take no stop.

## A rank standing over the Caves is fronted

The English titles come in two shapes and the file answers them differently,
which looks like an inconsistency and is the file's own settled habit.

A rank followed by a place in the genitive - `the Recluse, of the Kyiv Far
Caves` - puts the place first, as the register requires:

    কিয়েভের দূরবর্তী গুহার নির্জনবাসী

A rank followed by a bare see or town keeps the comma the English has, because
that is what the twenty-odd Confessor entries already print:

    the Confessor, of Decapolis      স্বীকারকারী, দেকাপোলিসের

Both patterns stood in the file before this vocabulary began - the Ascetic and
the Canonarch of the Far Caves fronted, the Deacon of the Near Caves and the
Dry of the Near Caves did not - and the tie is broken by the register itself,
which says the place comes first. Fronting is used for the Caves throughout.

The Fathers and the Synaxis entries are the exception and are left alone: they
say কিয়েভ দূর গুহার পিতারা and দূর গুহার পিতাদের স্মরণসভা, not দূরবর্তী, because
that is how the four entries already written say it.

## Spellings settled while writing the vocabulary

| the word | written | against | why |
|---|---|---|---|
| Crete | ক্রিট | ক্রীট | the names table, 4 to 1, and the `of Crete` entry beside it |
| Cyrrhus | কুররোস | সিরাস | 4 to 2 in the file |
| the Horde | হোর্দ | হোর্ড | 5 to 1 |
| China | চীন | চিন | 36 to 13 |
| Recluse | নির্জনবাসী | নিভৃতবাসী | 148 to 5 across the file and the names table |
| David | দাউদ | দায়ূদ | 22 to 1 |

**David is the one that goes against the brief and is written down for that
reason.** The prayers say দায়ূদ once, the Bengali biblical form; the names
table and this vocabulary say দাউদ twenty-two times between them. The rule
that the prayers win governs the register and the divine names, and the rule
that the names table decides governs how a saint is spelled. This is a saint's
name, so the table decides, and a card that spelled the Prophet-King one way
in his rank and another in the commemoration beside it would be a defect a
reader sees at once.

Where nothing was published at all, the Bengali biblical form is taken:
মশীহ for the Messiah, হবক্কূক for Habakkuk, যিহোশূয় for Joshua, তিশবীয় for
the Tishbite. **Joseph is two names, not one.** The scriptural Joseph is
যোষেফ, as the names table and the prayers have him; the later saints - the
Hymnographer, Volokolamsk - are জোসেফ, as the transcription rule requires.

## Spellings settled while writing the lives

The vocabulary and the names table were both written before the lives, and on
a handful of names they disagree with each other. Where they do, the rule is
the one already stated: the names table decides how a saint or a place is
spelled, because the table is what the reader sees as the title over the life.

| the name | written | against | why |
|---|---|---|---|
| Kronstadt | ক্রনস্টাট | ক্রনস্টাদ | the names table carries the title the life stands under |
| Irene, Great Martyr | আইরিন | ইরিনি | the same; ইরিনি stays for the virgin martyr of the three sisters |
| Chrysogonos | ক্রিসোগোনস | ক্রিসোগোনোস | the names table, in the title of the entry itself |
| Innocent of Moscow | ইনোকেন্ত | ইনোকেন্তিয়ুস | 8 to 1 across the vocabulary, the table and the lives |
| Diocletian | দিওক্লেতিয়ান | ডায়োক্লেটিয়ান | 8 to 1 |
| Nicomedia | নিকোমিদিয়া | নিকোমেডিয়া | a place, not a saint, so the whole of what is published decides: 49 to 15, and every one of the fifteen is in the table |
| Isauria | ইসাউরিয়া | ইসৌরিয়া | the same, 12 to 4 |
| Lycaonia | লিকাওনিয়া | লাইকোনিয়া | the same, 7 to 1 |
| Nicaea | নিকিয়া | নিসিয়া | the one place a count does not settle: 55 to 59 over everything, but 53 to 44 in the prose, which is what a life is. The table keeps নিসিয়া in its titles and is not touched from here |
| Nikon | নিকন | নিকোন | the table spells all four Nikons নিকন, so the saint's own name follows it and the vocabulary's নিকোন yields |
| Tyana | তুয়ানা | তিয়ানা | the count is 2 to 3 and settles nothing; the vocabulary's own gloss of the place breaks the tie, and the lives already carry it |
| Sebaste | সেবাস্তে | সেবাস্তি | 29 to 9 |
| the Maccabees | মাক্কাবীয় | ম্যাকাবি | 9 to 3; Solomonia's own name still follows the table |
| Lycia | লুকিয়া | লিকিয়া | 23 to 0. লিকিয়া appears to have 44 occurrences and has none: every one of them is the tail of কিলিকিয়া, Cilicia. Count a short name inside the longer names that contain it |
| Valerian | ভালেরিয়ান | ভ্যালেরিয়ান | 7 to 2, and the two are both in the table. The emperor and the martyr take the same form |
| Demetrius of Skepsis | দেমেত্রিয়াস | দিমিত্রিয়স | the table's only spelling of this name anywhere, against thirty-two elsewhere. A single table entry does not outweigh the whole of the published prose |
| Antioch | আন্তিওখ | - | 107 occurrences and no competitor. The city the Fathers keep returning to had settled itself before it was asked |
| Novgorod | নভগরদ | নভগোরদ | 145 to 4, and the four are all in the table |
| John Chrysostom | স্বর্ণমুখ যোহন | জন ক্রিসোস্তম | the table gives him স্বর্ণমুখ যোহন in all three of his commemorations, and স্বর্ণমুখ is the vocabulary's word for the golden mouth wherever it falls, on Georgia's and on Rus' own. ক্রিসোস্তম stands in one earlier life and is left there, being a quotation of the name rather than the name |
| Theoktistos of Novgorod | থিওক্তিস্তুস | থিওক্তিস্তোস | the table is divided against itself again, থিওক্তিস্তোস over his repose and থিওক্তিস্তুস over the translation of his relics, and the vocabulary's two settle it 3 to 1. Innocent's rule, applied a second time |
| Peter of Moscow | পিটার | পিতর | both of the metropolitan's own commemorations say পিটার and the vocabulary says পিতর once. পিতর is the Apostle's name, taken from the Scripture this site publishes, and it belongs to him |
| Sarov | সারভ | সারোভ | the table says সারোভ in all three of Seraphim's commemorations and the vocabulary says সারভ in all five of its own. Nicaea's rule decides it: the prose is what a life is |
| Basil | বেসিল | বাসিল | 85 to 28 across everything. The phrase মহান বেসিল and মহান বাসিল are tied 8 to 8, so the name itself decides and Basil the Great goes with the rest of the Basils |
| Chios | খিওস | কিওস | 20 to 8, and the eight are mostly in the table. Count a short name inside the longer names that contain it: the twenty apparent extra কিওস are the tails of আকাকিওস, লেউকিওস, আমফিলোখিওস and আভেরকিওস |
| Michael, Metropolitan of Kyiv | মীখায়েল | মিখাইল | 54 to 13 across everything, and the table gives this metropolitan মীখায়েল in his own title. মিখাইল stands where an earlier life carries it and is not disturbed |
| Mstislav of Novgorod | ম্স্তিস্লাভ | মস্তিস্লাভ | 6 to 2, the table among the six |
| Rostov | রোস্তভ | রোস্তোভ | 83 to 12 in the prose against 11 to 1 in the table. Sarov's rule again: the table keeps its own titles and the lives say রোস্তভ |
| Righteous | ধার্মিক | ধার্মিকা | the title does not take a feminine ending here. The names table puts the invariable form before a woman's name eight times and the feminine never - before Anna, before Elizabeth, before Glaphyra, before Glykeria, before Martha and Mary - while marking the feminine freely on the words that carry one there, ভাববাদিনী and কুমারী and রাজকুমারী. The thirteen feminines were this site's own later prose, which cannot outvote the table it was written from |
| Tabitha | টাবিথা, and দর্কা for the Greek | তাবিথা | the published Bengali New Testament reads both at Acts 9, and Holy Scripture outranks the names table wherever the two meet. The lives already had it |
| the type Monastic | শ্রদ্ধেয় | সন্ন্যাসী | the calendar's type column carries Monk, Monastic and Venerable as three words for two things. সন্ন্যাসী renders Monk, the man in the habit; শ্রদ্ধেয় renders both Monastic and Venerable, which are the honorific and not the office, and which the rank table above already gives one word |
| Lavra, archimandrite | লাভরা, আর্কিমান্ড্রাইট | লাভ্রা, আর্কিমান্দ্রিত | the names table gives আর্কিমান্ড্রাইট six times and the other form never, so the table decides; on লাভরা the table is tied two to two and the prose decides, 138 to 28. The rank table above said আর্কিমান্দ্রিত before anyone had counted, and is corrected |
| Sergius | সের্গিয়াস | সের্গি | the names table gives সের্গিয়াস sixteen times and the bare stem never. The lives had both, the genitive সের্গিয়ের thirty-six times among them; fifty instances are brought over. সের্গিয়েভ, the place, and সের্গিওপোলিস are different words and are untouched |
| iconographer | আইকন-চিত্রকর | আইকন-লিখিয়ে, আইকনশিল্পী | the names table gives আইকন-চিত্রকর in all five rows that carry the word - Rublev, Ananias, Gregory, Alypios, Lazarus - and neither of the others anywhere. Forty-four instances are brought over; the verb, to write an icon, is left as it stands |
| Jerusalem | জেরুজালেম | জেরুশালেম | the names table gives জেরুজালেম thirteen times and the other spelling never, and the prose already ran 153 to 41. A verse quoted from the published Bengali Scripture keeps whatever that edition prints |
| Serapion | সেরাপিওন | সেরাপিয়ন | the table spells him সেরাপিয়ন four times and সেরাপিয়োন twice, so it is divided against itself and the prose settles it at 10. Theoktistos' rule |
| Caesarea | কেসারিয়া | কাইসারিয়া | 112 to 14, and the fourteen were all written here. They are harmonised; কাইসারিয়াস, the man's name, is untouched |
| Palestine | প্যালেস্টাইন | ফিলিস্তিন | 70 to 5, and the five are all in the table |
| Barlaam of Khutyn | বারলাম | বার্লাম | 10 to 1, the one being his own commemoration. Sarov's rule |
| Euphrosyne | ইউফ্রোসিনি | এভফ্রোসিনে | the table is divided three ways over the same name, এভফ্রোসিনে three times and ইউফ্রোসিনে once, so the prose settles it at 9 |
| Herman of Kazan | হারমান | জার্মানুস | 25 to 10 across everything, the ten being the table's own titles |
| Herman, in general | হারমান | হেরমান, হের্মান | the table spells the Slavic Herman four ways across its own titles, so the prose settles all of them at 25. জার্মানুস is left to the Greek and Latin Germani, as সিরিল is left to the Greek Cyrils |
| Equal-to-the-Apostles | প্রেরিততুল্য | প্রেরিততুল্যা | the title does not take a feminine ending here. The names table gives প্রেরিততুল্য to Olga, to Mary Magdalene and to Thekla as readily as to Constantine and Vladimir, eight rows to none, and the vocabulary agrees eighteen times. The five feminine forms written into the lives and the calendar entries are brought back to it |
| Alexander | আলেকজান্ডার | আলেক্সান্দার | the names table gives it sixteen times and nothing else, and the lives agree 61 to 15. The vocabulary's আলেক্সান্দার, 24 of them, is the outlier and yields; Innocent's rule. আলেকজান্দ্রিয়া, the city, is a different word and is untouched |
| prince | রাজকুমার | রাজপুত্র | 599 to 83 across everything. The vocabulary says রাজকুমার 166 times and রাজপুত্র none, and the names table 34 to 1. The eighty-two strays are all in the prose and are brought over |
| Great Prince | মহান রাজকুমার | মহান রাজপুত্র | the same word and the same count, 72 to 15 |
| Right-believing | ধর্মনিষ্ঠ | সত্যবিশ্বাসী | the names table says ধর্মনিষ্ঠ eleven times and সত্যবিশ্বাসী none, and the lives agree 11 to 5. The vocabulary is alone the other way at 7 to 1; Innocent's rule |
| Passion-Bearer | যন্ত্রণা-বাহক | ক্লেশভোগী | the count is 26 to 25 and settles nothing on its own, but the table carries যন্ত্রণা-বাহক twice and ক্লেশভোগী never, and the prose runs 22 to 5 the same way. The vocabulary's twenty are the whole of the other side. The feminine যন্ত্রণা-বাহিকা stands where a woman bears it |
| Dialogist | সংলাপকার | সংলাপী | the names table carries সংলাপী in the one row it has for Saint Gregory of Rome and nowhere else; the prose says সংলাপকার six times and the vocabulary seven. The table decides where it is divided against itself or against a majority, not where a single row stands against thirteen with the prose and the vocabulary agreeing. সংলাপকার stands, and the one table row is the outlier |
| Rostov | রোস্তভ | রোস্তোভ | the names table is divided against itself, eleven rows to one, and where it is divided the prose decides: the lives say রোস্তভ seventy-three times and রোস্তোভ never |
| Alypius | আলিপি for the Slav, আলিপিয়াস for the Greek | - | the table spells the iconographer of the Caves আলিপিওস and the stylite of Adrianopolis আলিপিয়াস, and neither has any prose behind it; the prose writes the Caves iconographer আলিপি four times, which is the Slavic form of his name, so the split follows Cyril and Herman: the Slav keeps his own form and the Greek his |
| Job | ইয়োব | জব | the Bengali Old Testament titles its eighteenth book ইয়োব, so the name is Scripture's before it is the calendar's, and Job of Pochaiv takes it too |
| Basil | বেসিল | বাসিল | the table is divided against itself, 13 to 12, so the prose settles it at 128 to 51 |
| Demetrius of Priluki | শ্রদ্ধেয় দেমেত্রিয়াস, অলৌকিককর্মী | বন্দনীয় দেমেত্রিওস, আশ্চর্যকারক | his row is the only one on the site that says বন্দনীয় for Venerable and আশ্চর্যকারক for Wonderworker; the prose writes দেমেত্রিয়াস 44 times and অলৌকিককর্মী throughout, and the two site-wide words are not abandoned for one title |
| Athos | আথোস | এথোস | 75 to 1, and the one is a table title. Sarov's rule |
| Chalcedon | চ্যালসিডন | কালকেডন | 39 to 16 in the prose, though the table gives কালকেডন to the Chalcedonian saints' own titles; the sixteen were harmonised where they stood, the Auxentius life among them |
| Christ | খ্রীষ্ট | খ্রিস্ট | 1,837 to 3 in the prose and 147 to nil in the prayers; the three were harmonised where they stood |
| Peter | পিতর for the apostle, পিটার for the rest | - | the Bengali New Testament names the apostle পিতর at Matthew 16:18, and the prose follows it; the table gives পিটার to the calendar's other Peters, 17 rows to 8, so the split follows Cyril, Herman and Alypius: Scripture keeps its form and the later men keep theirs |
| Silvanus | সিলভানাস | সিলভানুস | all four rows of the table and three of the four in the prose. The one exception, among the seven sons of Felicitas, was harmonised where it stood |
| Anthony | অ্যান্থনি | আন্তোনি | the table gives অ্যান্থনি to Anthony the Great and to the founder of the Caves, twelve rows to five, and keeps আন্তোনি for the Slavic and Latin martyrs, the three of Vilnius among them. The prose agrees at 80 to 2 once the Antoninas and Antoniuses are excluded from the count, and the two were harmonised. The vocabulary file says আন্তোনি throughout and is a job of its own |
| the Caves | নিকটবর্তী গুহা, দূরবর্তী গুহা | নিকট গুহা, দূর গুহা | the table and the lives agree, 26 and 26 against 4, and 48 and 58 against 9 and 1. The vocabulary file has the short forms and is left alone |
| Simeon of Serbia | সিমেওন | শিমিয়োন, সিমিওন | the table spells Stephen Nemanja two ways across its own two rows for him, so it is divided against itself and the prose settles it at 8. This is the Serbian monk alone; every other Simeon on the calendar keeps শিমিয়োন, which the table gives to all thirteen of its other rows |
| John of Damascus | দামেস্কের যোহন | দামাস্কাসের যোহন | both of his rows say দামেস্ক, and the epithet is a saint's title, which the table decides. The city of the Acts keeps দামাস্কাস, which is how the Bengali New Testament names it at Acts 9:2 |
| Cosmas of Maiuma | কোসমাস | কসমাস | 26 to 2 in the prose. Sarov's rule |
| Therapon | ফেরাপন্ত for the Russian, থেরাপোন for the Greeks | - | the vocabulary already names this saint শ্বেত হ্রদ ও মোঝাইস্কের সন্ত ফেরাপন্ত, and his own monastery ফেরাপন্তভ; the bishops of Cyprus and Sardis and the abbot of Monza keep থেরাপোন, as their English keeps Therapon. The split follows Cyril, Herman and Peter |

## The hundred and nineteen calendar entries written before the lives

`data/saint-info.v1.bn.json` held 119 entries before the lives were begun,
and they are in a different Bengali from everything else the site publishes
here. They write খ্রিস্ট where the rest writes খ্রীষ্ট, বন্দনীয় where the rest
writes শ্রদ্ধেয়, and Bengali numerals where the rest writes Western ones.

The counts are not close. Across the lives, the vocabulary, the prayers and
the names table: খ্রীষ্ট 2,178 to 68, শ্রদ্ধেয় 842 to 25, Western digits 8,413
to 656 - and in each case those 119 entries are the whole of the minority.

So the remaining 1,337 calendar entries are written in the register the rest
of the site uses, and the short entry for a saint is told the same way his
long life tells it, since they are the same account at two lengths. The 119
are left where they are for now: they are another pass's work, they are
already published, and the queue does not offer them.


Innocent is the one that goes the other way, and it is not an exception to the
rule but the rule applied to a count: the table itself spells him ইনোকেন্ত
twice, ইনোসেন্ট twice and ইনোকেন্তিয়ুস once, so the table is not of one mind
and the whole of what is published decides. It decides ইনোকেন্ত, which the
vocabulary carries five times over, and that form now stands in every life of
every Innocent, including the two whose own headings say ইনোসেন্ট. A heading
that disagrees with its life is the smaller fault: three saints of one name
spelled two ways in the prose would be the larger.

A quotation from an edition is reproduced as the edition has it, so where the
Bengali New Testament writes জর্ডন in Matthew 4:15 and this site's own prose
writes জর্ডান, the two stand side by side and neither is corrected. The same
holds for সবূলূন and নপ্তালি, which no other file here carries: they are the
edition's, taken from the edition.

## A figure of Holy Scripture is named as the Scripture names him

The rule that the names table decides a saint's spelling holds for the saints
of the calendar. It does not hold against Holy Scripture. Where the person is
in the Bible this site publishes, that edition decides, because a reader who
meets him in the reading and again in his life must meet the same name.

So the father of the Forerunner is সখরিয়, as the New Testament and the
vocabulary both write him, though the names table titles his commemoration
জাখারিয়া; the prophetess who met the Lord in the Temple is হান্না, as Luke
2:36 writes her, though her commemoration is titled আন্না; Abel is হেবল and
his brother কয়িন, as Genesis 4 has them; and the same rule keeps দাউদ, যোষেফ, মোশি, শৌল and গলিয়াথ where
the editions put them. The title over the life may therefore differ from the
first line of the life itself, and that is the smaller fault: the alternative
is Scripture contradicted on the page that quotes it.

## What the Bengali Scriptures here do not carry

The Bengali Old Testament published on this site is the Bengali
Contemporary Version, and `scripture/index.json` says of it plainly
that it carries the thirty-nine books of the Hebrew canon and not the
books the Church reads with them. `scripture/bn/` holds exactly those
thirty-nine files, and `scripture/bn/27.json`, Daniel, runs to twelve
chapters: no Susanna, no Bel and the Dragon, no Song of the Three
Youths.

So a Bengali life may not quote from any of those books. The lives of
Daniel and of Habakkuk tell Susanna and the feeding in the lions' den
in prose and quote nothing, because there is no received Bengali text
here to quote.

This is the case docs/REPOSITORY_GUIDE.md calls the canon deciding, and it is written
here so the next lane finds it stated rather than discovering it at a
verse. Choosing an edition is not this lane's work; recording what the
one in place does not have is.

## Two entries in the names table carry Devanagari

`data/saint-names.v1.bn.json` writes the word for hierarch with its middle
syllables in Devanagari rather than Bengali in exactly two commemorations,
Blaise of Sebaste and Haralambos of Magnesia. The same two lines are in
`data/calendar-names.v1.bn.json`. Both files are built from `NAMES_I18N` in
`index.html`, which is where the fault is and where it has to be fixed; the
lives write the word correctly and leave the table alone.

## Russian place names are the names table's, not the ear's

The 1,528 commemorations already transcribe the Slavic places, and where they
do, their spelling stands over anything a batch would reach for unprompted. The
vowels are the trap: Bengali will happily hear an -o- that the names table does
not write.

| place | names table | wrong form found and corrected |
|---|---|---|
| Novgorod | নভগরদ 34 (নভগোরদ 3) | নভগরোদ, 99 entries |
| Pskov | প্সকোভ 10 (প্সকভ 4) | পস্কভ, 43 entries |
| Vologda | ভোলোগদা 21 | ভোলোগ্দা, 50 entries |
| Tver | তভের 3 (টভের 2) | ত্ভের, 2 entries |
| Gdov | গদোভ 4 | গদভ, 4 entries |
| Solovki | সোলোভকি 5 | সলোভকি, 22 entries |
| Bithynia | বিথিনিয়া 20 | বিথুনিয়া, 30 entries |

Count the place in `data/saint-names.v1.bn.json` before writing it the first
time. Where the names table does not carry the place at all, transcribe it as
the table transcribes its neighbours and keep that form for every later entry.

## Where the names table and the prayers disagree

The rule the brief gives is that the prayers win, and the names table decides
only the ranks and the spelling of names and places. One feast shows why. The
Exaltation of the Cross is উন্নয়ন in the names table (4) and উত্তোলন in the
prayers (1). উন্নয়ন in living Bengali means development, which is not what is
done to the Cross on the fourteenth of September; the prayers say উত্তোলন,
lifting up, and the prayers win. The file writes উত্তোলন.

## The order of work

    python3 tools/loop.py terms bn --start Bengali
    python3 tools/loop.py terms bn --next 40
    python3 tools/check_register.py --lang bn

`tools/saint_terms/bn.py` is written entirely as `TEXT`; `PARTS` and `expand()`
are optional and the builder calls `expand()` only if it exists. Deciding, for
each of ten thousand phrases, whether it is an atom or a compound is a judgement
per phrase, and a judgement per phrase is a stop per phrase. Write them out and
factor later, or never. See `docs/LOOP.md`.

## What a body is called in the directory

The ranks on `/churches` are read off the names
`tools/directory_names/bn.py` already gives these bodies.

| Eparchy, Diocese, Bishopric, Episcopate | ধর্মপ্রদেশ |
| Metropolis, Metropolia, Archdiocese, Archbishopric, Metropolitanate | মহাধর্মপ্রদেশ |

Bengali writes one word for a Metropolis and for an Archdiocese. The bishops
themselves are kept apart - the rank table has মেট্রোপলিটন for the Metropolitan
and আর্চবিশপ for the Archbishop - but no second territory noun has ever been
written here, and bn.py gives মহাধর্মপ্রদেশ to every row of both kinds. There
is no rival form to count, so nothing was chosen; what the site publishes is
what the rank says, and the distinction waits on a real source rather than
on a phrase assembled here.
