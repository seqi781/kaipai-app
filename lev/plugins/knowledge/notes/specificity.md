---
id: specificity
title: 具体化
title_en: Be specific
topic: story
tags: [文案, 细节, 可信度]
sources: [vyralcontent/content-skills, Liamrjohnston/hook-master-skill, liuhaisi2026212-maker/taishang-laojun, kangarooking/viral-copywriting-skill, Shanyin-ai/shanyin-screenwriting-master]
---
具体化就是把空话换成数字、名字、细节和感官描写。具体的句子让人觉得「说话的人真在场」，所以被相信、被记住、被搜到；空泛的句子从耳边滑过去。钩子、标题、证据、故事、卖点，都靠它。

## 怎么做
1. **数字要准**：「47 次」比「几十次」可信，「413 块」比「400 块」可信。时间、钱、次数、人数都给单位。
2. **说名字**：地名、品牌、人名、日期。「一个小县城」不如「河南兰考」，「前几年」不如「2019 年冬天」。
3. **给一个只有在场的人才知道的细节**：每个说法配一个。「他很节省」不如「他的雨伞用胶布缠了三圈」。
4. **写感官**：声音、气味、手感、温度，让观众脑子里有画面。「好吃」不如「咬下去先是脆的一声，然后热油从里面流出来」。
5. **动词要狠**：「烧掉 4000 块」比「花了 4000 块」有分量。
6. **用观众会搜的名词**：「扫地机器人」不要写成「智能清洁伙伴」；比喻要大白话，不要文艺腔。
7. **把术语翻成后果**：讲钱、时间、生活会怎样。「流动性危机」不如「今晚十二点前凑不出三千万，银行就收贷」。

## 空泛和具体
| 空泛 | 具体 |
|---|---|
| 「涨粉很快」 | 「7 个月，400 粉到 20 万。」 |
| 「这个方法很省时间」 | 「以前做账一晚上，现在 20 分钟。」 |
| 「这家店很火」 | 「下午三点，门口还排着 40 个人。」 |
| 「房间很小」 | 「张开双臂能同时摸到两面墙。」 |
| 「失败了很多次」 | 「第 11 版配方还是胀瓶。」 |

## 不要编
- 没有的数字不要编。写脚本时留占位符，比如「【价格？】」「【用了几天？】」，问用户要。
- 事实保持原来的大小：「近 5 万」不要写成「5 万+」，「据报道」不要写成「实锤」。
- 一句话最多一个关键数字，一屏最多三个数字，多了谁也记不住。

## 常见错误
- 假精确：编出来的「93.7% 的人」，一查就穿。
- 细节和主题无关：具体了，但不重要。
- 用形容词堆砌代替细节：「超级无敌好用」。
- 术语不翻译，只有同行听得懂。

## 在开拍里
- 写旁白和字幕前，先从用户那里拿到真实的数字和名字：问用户，或者从他的素材里找（采访、口播用 `transcribe` 转成文字）。公开事实可以用 `web_read`、`wiki_search` 查，查不到的就不说。
- 关键数字打在画面上：片段 `text` 配 `text_style: "title"`；一组数字用 Remotion 的 `data-bars`，`headline` 会从 0 数上去（见 [[data-visualization]]）。
- 生成画面的提示词也要具体：不写「一个杯子」，写「一只掉了瓷的白色搪瓷杯」（见 [[video-prompt-anatomy]]）。
- 钩子里的数字最管用，见 [[hook-formulas]]；细节怎么用画面演出来，见 [[show-dont-tell]]；句子怎么说得顺，见 [[voiceover-writing]]。

<!-- en -->
Being specific means replacing vague words with numbers, names, details and sensory words. A specific line makes the speaker sound like they were there, so it gets believed, remembered and found in search; a vague one slides past. Hooks, titles, proof, stories and product claims all depend on it.

## How
1. **Exact numbers**: "47 times" beats "dozens of times"; "$413" sounds more real than "$400". Give time, money, counts and people their units.
2. **Name things**: places, brands, people, dates. "Springfield, Ohio" beats "a small Midwest town"; "the winter of 2019" beats "a few years ago".
3. **One detail only someone who was there would know**, for every claim. "He's frugal" is weaker than "his umbrella is held together with three loops of tape".
4. **Use the senses**: sound, smell, texture, temperature, so the viewer gets a picture. "Delicious" is weaker than "a crunch first, then hot oil runs out".
5. **Hard verbs**: "I burned $4,000" carries more than "I spent $4,000".
6. **Use the nouns people search for**: "robot vacuum", not "smart cleaning companion"; keep metaphors plain, not literary.
7. **Translate jargon into consequences**: money, time, daily life. Instead of "a liquidity crisis": "if they can't find $3 million by midnight, the bank pulls the loan."

## Vague vs specific
| Vague | Specific |
|---|---|
| "My account grew fast" | "400 followers to 200,000 in seven months." |
| "This saves a lot of time" | "Bookkeeping used to take an evening. Now it's 20 minutes." |
| "This place is popular" | "3 p.m. on a Tuesday and 40 people are still in line." |
| "The room is tiny" | "Arms out, I can touch both walls." |
| "It failed many times" | "Recipe version 11 still swelled the jars." |

## Don't invent
- Never make up a number you don't have. Leave a placeholder in the script, like "[price?]" or "[how many days?]", and ask the user.
- Keep facts at their true size: "almost 50,000" doesn't become "50k+", "reportedly" doesn't become "confirmed".
- One key number per sentence, at most three numbers on screen at once; beyond that nobody remembers any of them.

## Common mistakes
- Fake precision: an invented "93.7% of people" falls apart the moment someone checks.
- Details that are specific but irrelevant.
- Piling up adjectives instead of a detail: "insanely, ridiculously good".
- Jargon left untranslated, so only insiders follow.

## In 开拍
- Before writing voice-over or captions, get the real numbers and names from the user: ask, or find them in their material (`transcribe` interviews and talking-head footage). Public facts can be checked with `web_read` and `wiki_search`; what you can't confirm, leave out.
- Put the key number on screen: the segment's `text` with `text_style: "title"`; for a set of numbers, Remotion's `data-bars`, whose `headline` counts up from zero ([[data-visualization]]).
- Be specific in generation prompts too: not "a mug" but "a chipped white enamel mug" ([[video-prompt-anatomy]]).
- Numbers work hardest in hooks ([[hook-formulas]]); acting a detail out on screen is [[show-dont-tell]]; making the sentences sound natural is [[voiceover-writing]].
