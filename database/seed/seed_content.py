"""Hand-written demo content used by seed.py (English, like the app's UI)."""

# username, display name, bio, interests (category slugs), activity weight (how much they post/interact)
USERS = [
    ("marta.greenhouse", "Marta Sousa", "Greenhouse in Gaia, too many tomatoes. Seed swapper.", ["vegetables-herbs", "care-tips", "flowers"], 3),
    ("joao_cactos", "João Pereira", "Cacti and succulents only. 140 pots and counting 🌵", ["succulents", "plant-id"], 3),
    ("inesplants", "Inês Carvalho", "Apartment jungle in Porto. Aroids, mostly.", ["houseplants", "care-tips", "pests-diseases"], 3),
    ("tiago.bonsai", "Tiago Martins", "Bonsai beginner since 2019. Junipers and maples.", ["trees-shrubs", "care-tips"], 2),
    ("sofia_flores", "Sofia Almeida", "Balcony flowers and a very spoiled orchid.", ["flowers", "houseplants"], 2),
    ("rui.horta", "Rui Costa", "Allotment in Matosinhos. Organic, no-dig.", ["vegetables-herbs", "pests-diseases"], 2),
    ("ana.monstera", "Ana Ribeiro", "Monstera mum. Propagation addict.", ["houseplants", "care-tips"], 3),
    ("pedro_jardim", "Pedro Fernandes", "Landscape architecture student @ UPorto.", ["trees-shrubs", "flowers", "plant-id"], 2),
    ("beatriz.verde", "Beatriz Lopes", "Plant ID nerd. Ask me what that weed is.", ["plant-id", "pests-diseases", "houseplants"], 2),
    ("miguel_suculentas", "Miguel Rocha", "Echeverias, haworthias and bad puns.", ["succulents", "houseplants"], 1),
    ("carolina.herbs", "Carolina Dias", "Cooking with what I grow on my windowsill.", ["vegetables-herbs", "care-tips"], 2),
    ("diogo.plantas", "Diogo Gomes", "New to plants, killing them slowly but learning.", ["houseplants", "care-tips", "plant-id"], 1),
    ("leonor_orquideas", "Leonor Santos", "Orchids, orchids, orchids. Phalaenopsis rescue.", ["flowers", "houseplants", "care-tips"], 2),
    ("andre.olival", "André Oliveira", "Family olive grove in Trás-os-Montes.", ["trees-shrubs", "pests-diseases"], 1),
    ("rita_terrario", "Rita Moreira", "Terrariums and tiny plants.", ["houseplants", "succulents"], 1),
    ("goncalo.gardens", "Gonçalo Teixeira", "Weekend gardener, weekday developer.", ["vegetables-herbs", "trees-shrubs", "flowers"], 1),
    ("emma_in_porto", "Emma Clarke", "Erasmus in Porto, adopting every plant I see.", ["houseplants", "flowers", "plant-id"], 2),
    ("lucas.bugs", "Lucas Neves", "Biology MSc. Integrated pest management.", ["pests-diseases", "vegetables-herbs"], 1),
    ("mariana_cuida", "Mariana Pinto", "Plant sitter. I'll keep your ferns alive.", ["care-tips", "houseplants", "flowers"], 1),
    ("filipe.roses", "Filipe Cardoso", "Old garden roses and camellias. Porto classics.", ["flowers", "trees-shrubs"], 1),
]

PASSWORD = "UPlantsDemo2026!"
EMAIL_DOMAIN = "demo.uplants.test"

# Places for live posts: name, lat, lon
PLACES = [
    ("Porto, Portugal", 41.1579, -8.6291),
    ("Jardins do Palácio de Cristal, Porto", 41.1478, -8.6266),
    ("Jardim Botânico do Porto", 41.1546, -8.6436),
    ("Parque de Serralves, Porto", 41.1597, -8.6597),
    ("Vila Nova de Gaia, Portugal", 41.1239, -8.6118),
    ("Matosinhos, Portugal", 41.1844, -8.6963),
    ("Parque da Cidade, Porto", 41.1688, -8.6779),
    ("Braga, Portugal", 41.5454, -8.4265),
    ("Coimbra, Portugal", 40.2033, -8.4103),
    ("Jardim Botânico de Lisboa", 38.7180, -9.1500),
    ("Aveiro, Portugal", 40.6405, -8.6538),
    ("Mirandela, Portugal", 41.4850, -7.1820),
]

DEVICES = ["samsung SM-A546B", "Google Pixel 7", "Xiaomi 2201117TG", "OnePlus CPH2449", "motorola moto g54 5G", "samsung SM-S911B"]

# photo key -> (title, description, tags, live?)
PHOTO_POSTS = {
    "monstera": ("New leaf unfurling!", "Third fenestrated leaf this year. Moved her closer to the east window in September and she's been pushing out leaves every 3 weeks.", ["monstera", "aroids", "newleaf"], True),
    "pothos": ("Golden pothos taking over the shelf", "Started as a single cutting from a friend two years ago. Now it trails almost to the floor. Zero effort plant honestly.", ["pothos", "trailing", "easycare"], False),
    "fiddle_leaf": ("Fiddle leaf fig in the wild", "Saw this giant at the botanical garden and now I understand why mine sulks indoors. They want SUN.", ["ficus", "fiddleleaf", "botanicalgarden"], True),
    "snake_plant": ("Snake plants growing in the ground", "Never seen sansevierias this happy. Planted straight in gravelly soil, full sun. Mine on the windowsill is jealous.", ["sansevieria", "snakeplant"], False),
    "peace_lily": ("Peace lily finally flowered", "After a year of just leaves she gave me a flower. The trick was a brighter spot (not direct sun) and feeding once a month.", ["peacelily", "spathiphyllum", "flowers"], False),
    "zz_plant": ("ZZ plant: 2 years, watered maybe 20 times", "If you travel a lot this is the plant for you. Water when the soil is fully dry, that's it.", ["zzplant", "lowlight", "beginner"], False),
    "pilea": ("Pilea leaves up close", "Look at those coin leaves. She's pushing out pups at the base, anyone in Porto want one?", ["pilea", "pups", "swap"], True),
    "spider_plant": ("Spider plant flowering", "Tiny white flowers before the babies appear. Mine is producing runners like crazy this autumn.", ["spiderplant", "chlorophytum"], False),
    "calathea": ("Calathea orbifolia at the conservatory", "Huge round leaves, perfect humidity in there. Mine at home has crispy edges no matter what I do...", ["calathea", "humidity", "prayerplant"], True),
    "alocasia": ("Alocasia collection, garden edition", "Moved them outside for the summer and they doubled in size. Bringing them back in before the cold.", ["alocasia", "aroids", "collection"], False),
    "echeveria": ("Echeveria elegans in Setúbal", "Found this perfect rosette on a walk. That blue colour is from the sun stress, mine at home is much greener.", ["echeveria", "succulents", "portugal"], True),
    "aloe": ("Aloe vera flowering in Lanzarote", "Holiday throwback. Wild aloes everywhere, all in bloom.", ["aloe", "aloevera", "travel"], False),
    "haworthia": ("Haworthia zebra cluster", "These are so underrated. Low light, slow growth, but they cluster beautifully.", ["haworthia", "zebraplant", "succulents"], False),
    "jade": ("My jade's trunk is getting thick", "15 years old, inherited from my grandmother. Pruned it last spring and it branched out nicely.", ["jadeplant", "crassula", "heirloom"], False),
    "mammillaria": ("Mammillaria blooming in December?", "Confused cactus decided it's spring. Not complaining.", ["mammillaria", "cactus", "bloom"], False),
    "lithops": ("Living stones, finally flowering", "Took 3 years from seed. The trick is to NOT water them while they're splitting leaves.", ["lithops", "livingstones", "seedgrown"], True),
    "christmas_cactus": ("Christmas cactus right on time", "Buds started forming when the nights got longer. Keep it away from lamps in the evening if you want flowers!", ["schlumbergera", "christmascactus", "holiday"], False),
    "tomato": ("Last tomatoes of the season", "October harvest from the greenhouse in Gaia. Cherry types kept going much longer than the big ones.", ["tomatoes", "harvest", "greenhouse"], False),
    "basil": ("Basil leaf in the morning light", "Windowsill basil. Pinch the tops and it never stops.", ["basil", "herbs", "windowsill"], False),
    "mint": ("Mint in a pot (lesson learned)", "Planted it in the ground once. Never again. Pot only!", ["mint", "herbs", "invasive"], True),
    "rosemary": ("Rosemary flowering in November", "The bees are still out because of the rosemary. Mediterranean herbs are the best for our climate.", ["rosemary", "pollinators", "herbs"], True),
    "pepper": ("Baby bell pepper", "First pepper from a plant I overwintered indoors. Small but proud.", ["peppers", "capsicum", "overwintering"], False),
    "lettuce": ("Lollo bionda lettuce", "Cut-and-come-again lettuce, sowing a new row every two weeks.", ["lettuce", "salad", "succession"], True),
    "orchid": ("Rescued Phalaenopsis reblooming", "Bought for 3€ in the discount corner, no roots left. One year later, look at her.", ["orchids", "phalaenopsis", "rescue"], False),
    "rose": ("White rose from the old garden", "My grandfather planted this rose in the 70s. Still the best scent in the garden.", ["roses", "heirloom", "scent"], True),
    "lavender": ("Painted lady on the lavender", "Lavender = butterfly magnet. Planting more along the fence next spring.", ["lavender", "butterflies", "pollinators"], True),
    "hydrangea": ("Blue hydrangeas at dusk", "Acidic soil = blue flowers. My neighbour's are pink because of the lime in her soil.", ["hydrangea", "soilph", "blue"], False),
    "sunflower": ("Sunflower that grew from bird seed", "Didn't plant it. Birds did. Over 2 metres tall!", ["sunflower", "volunteer", "summer"], False),
    "geranium": ("Geranium on the balcony", "The classic Portuguese balcony plant. Survives heat, wind and me forgetting to water.", ["geranium", "pelargonium", "balcony"], False),
    "bougainvillea": ("Bougainvillea goals", "Holiday inspiration. Going to try one in a big pot on the terrace.", ["bougainvillea", "terrace", "travel"], False),
    "japanese_maple": ("Japanese maple in autumn", "Peak colour this week. Worth every euro.", ["acerpalmatum", "japanesemaple", "autumn"], True),
    "olive": ("1600-year-old olive tree", "Visited this ancient olive tree. Makes our family grove look like babies.", ["olivetree", "ancienttrees", "olea"], False),
    "camellia": ("First camellia of the season", "Porto is camellia city. This one is from the garden behind my building.", ["camellia", "porto", "winterflowers"], True),
    "lemon_tree": ("Lemons from the potted tree", "Potted lemon on the terrace gave us 14 lemons this year. Feed with citrus fertiliser from spring to autumn.", ["lemon", "citrus", "pottedtree"], False),
    "bonsai": ("Bonsai exhibition inspiration", "Saw this forest planting at an exhibition. One day...", ["bonsai", "juniper", "forest"], False),
    "repotting": ("Repotting day", "Three plants into fresh mix today. Chunky mix for the aroids: bark, perlite, a bit of coir.", ["repotting", "soil", "aroids"], False),
    "watering": ("Teaching the next generation", "My niece is officially in charge of watering when I'm away. So far so good.", ["watering", "kids", "gardening"], False),
    "propagation": ("Rooted cuttings ready to pot up", "Two weeks in water, now they have good roots. Moving them to soil this weekend.", ["propagation", "cuttings", "roots"], False),
    "aphids": ("Aphids everywhere on my stems", "Found these on my milkweed today. Spraying with soapy water, anyone have a better idea?", ["aphids", "pests", "help"], True),
    "powdery_mildew": ("Powdery mildew on the courgettes", "Every year in autumn. Removing the worst leaves and spraying diluted milk (1:9) on the rest.", ["powderymildew", "fungus", "courgette"], False),
    "mealybug": ("Is this a mealybug?", "Found this white fuzzy thing on my succulent pot. Please tell me it's not what I think.", ["mealybug", "pests", "help"], False),
    "spider_mite": ("Spider mite close-up", "Macro shot of a two-spotted spider mite. This is what's making your calathea leaves speckled.", ["spidermites", "macro", "pests"], False),
    "hoya": ("Hoya carnosa flowers smell amazing", "Porcelain flowers with a little drop of nectar. The scent at night is unreal.", ["hoya", "waxplant", "scent"], False),
    "peperomia": ("What peperomia is this?", "Saw it at the conservatory. Thick round leaves. Obtusifolia? Or something else?", ["peperomia", "plantid"], True),
    "oxalis": ("Purple shamrock opening up", "Oxalis triangularis closes its leaves at night and opens in the morning. My favourite plant to watch.", ["oxalis", "purpleshamrock", "movingplants"], False),
    "tradescantia": ("Tradescantia zebrina: plant ID help", "My friend gave me this cutting. Is it zebrina or something else? The silver stripes are so shiny.", ["tradescantia", "plantid", "cutting"], True),
}

# category slug, title, description, tags
TEXT_POSTS = [
    ("care-tips", "How often should I water in winter?", "My plants dry out much slower now that it's cold. Is once every 2-3 weeks too little for a pothos?", ["watering", "winter", "help"]),
    ("care-tips", "The finger test is all you need", "Stick your finger 2-3 cm in the soil. Dry? Water. Moist? Wait. Forget watering schedules, every plant and every room is different.", ["watering", "beginner", "tips"]),
    ("care-tips", "Bottom watering changed my life", "Put the pot in a bowl of water for 20 minutes. Roots drink what they need and fungus gnats hate the dry top layer.", ["bottomwatering", "fungusgnats", "tips"]),
    ("care-tips", "Why are my leaves turning yellow?", "Lower leaves on my monstera turning yellow one by one. No pests that I can see. Overwatering?", ["yellowleaves", "monstera", "help"]),
    ("care-tips", "Grow lights: worth it in Porto winters?", "North-facing apartment, grey sky for weeks. Thinking of buying a full-spectrum LED. Any recommendations?", ["growlights", "lowlight", "winter"]),
    ("care-tips", "Don't repot in winter (usually)", "Unless the plant is dying or root bound to the point of cracking the pot, wait until spring. Roots barely grow in the cold months.", ["repotting", "winter", "tips"]),
    ("care-tips", "Humidity trays are mostly a myth", "Did the maths with a hygrometer: pebble tray raised humidity around my calathea by 2%. Grouping plants together did more.", ["humidity", "calathea", "myths"]),
    ("care-tips", "Fertiliser schedule for houseplants", "Spring-summer: half strength every 2 weeks. Autumn: once a month. Winter: nothing. Works for most of my collection.", ["fertiliser", "schedule", "houseplants"]),
    ("care-tips", "Rainwater vs tap water", "Porto tap water is fairly soft so most plants don't mind, but my calatheas and carnivorous plants only get rainwater.", ["water", "rainwater", "calathea"]),
    ("care-tips", "Going on holiday for 2 weeks, what do I do?", "40 plants, no plant sitter. Wick watering? Self-watering globes? Help!", ["holiday", "selfwatering", "help"]),
    ("care-tips", "Cleaning leaves = more light", "Wiped the dust off my fiddle leaf with a damp cloth and it's like it got an extra window. Do it once a month.", ["cleaning", "leaves", "ficus"]),
    ("houseplants", "Best low-light plants for a north room?", "My room gets almost no direct sun. So far: ZZ, snake plant, pothos. What else survives?", ["lowlight", "recommendations"]),
    ("houseplants", "Monstera vs Thaumatophyllum, which to buy?", "Have space for one big plant in the living room. Leaning towards monstera but the split-leaf philodendron is cheaper.", ["monstera", "philodendron", "advice"]),
    ("houseplants", "Plant shop haul in Baixa", "Got a hoya, two peperomias and a tiny alocasia. My wallet is crying.", ["haul", "plantshopping", "porto"]),
    ("houseplants", "My calathea is praying at night", "Leaves go up at night and down in the morning. Didn't know plants could move this much!", ["calathea", "prayerplant", "nyctinasty"]),
    ("houseplants", "Aroid soil recipe", "40% orchid bark, 30% perlite, 20% coco coir, 10% worm castings. Roots love it, never had root rot since.", ["soil", "aroids", "recipe"]),
    ("houseplants", "Anyone in Porto want to swap cuttings?", "Have pothos marble queen, tradescantia nanouk and philodendron brasil cuttings. Looking for hoyas!", ["swap", "cuttings", "porto"]),
    ("succulents", "Etiolated echeveria: what now?", "My echeveria stretched towards the window. Behead and re-root, or just give it more light?", ["etiolation", "echeveria", "help"]),
    ("succulents", "Gritty mix for cacti", "50% pumice or lava rock, 25% coarse sand, 25% cactus soil. Water drains in seconds.", ["soil", "cactus", "gritty"]),
    ("succulents", "Succulents don't like 'a little water often'", "Water deeply, then let the soil dry completely. Little sips keep the roots shallow and weak.", ["watering", "succulents", "tips"]),
    ("succulents", "Leaf propagation update: week 6", "Out of 30 echeveria leaves, 22 have roots and 15 have baby rosettes. Patience pays off.", ["propagation", "echeveria", "leaves"]),
    ("succulents", "Cactus winter dormancy", "Stopped watering all my cacti in November. Cool and dry winter = lots of flowers in spring.", ["dormancy", "cactus", "winter"]),
    ("succulents", "Why is my aloe turning brown?", "Leaves going reddish-brown at the tips. It's on a sunny balcony. Sunburn or too cold?", ["aloe", "help", "sunstress"]),
    ("vegetables-herbs", "What to plant in November in Portugal?", "Garlic, broad beans, peas, onions, cabbage, lettuce. Garlic goes in this weekend!", ["november", "sowing", "calendar"]),
    ("vegetables-herbs", "Broad beans are in!", "Sowed two rows of favas today. Old-timers say before São Martinho, so I'm right on time.", ["favas", "broadbeans", "sowing"]),
    ("vegetables-herbs", "No-dig bed, year one results", "Cardboard + 10 cm of compost in March. Zero digging, almost zero weeds, best courgettes I've ever had.", ["nodig", "compost", "results"]),
    ("vegetables-herbs", "Basil keeps dying indoors in winter", "Supermarket basil dies within two weeks every time. What's the trick?", ["basil", "indoor", "help"]),
    ("vegetables-herbs", "Saving tomato seeds", "Ferment the seeds in a jar with a bit of water for 3 days, rinse, dry on paper. Done. Free tomatoes next year.", ["seedsaving", "tomatoes", "tips"]),
    ("vegetables-herbs", "Herb spiral built this weekend", "Rosemary and thyme on top (dry), parsley and mint at the bottom (wet). One small space, many microclimates.", ["herbspiral", "permaculture", "herbs"]),
    ("vegetables-herbs", "Kale survived the first frost", "And it tastes sweeter now. Frost turns starch into sugar in brassicas.", ["kale", "frost", "winter"]),
    ("flowers", "Tulip bulbs: plant now!", "In Portugal put the bulbs in the fridge for 6-8 weeks first, then plant in December. Our winters aren't cold enough.", ["tulips", "bulbs", "tips"]),
    ("flowers", "Orchid roots: green vs silver", "Silver = dry, water it. Green = still wet, wait. Clear pots make this so easy.", ["orchids", "watering", "roots"]),
    ("flowers", "Deadheading = more flowers", "Remove the spent flowers before they make seeds and the plant keeps blooming. Works for geraniums, roses, cosmos...", ["deadheading", "tips", "balcony"]),
    ("flowers", "Camellia buds dropping before opening", "Every year my camellia drops half its buds. Read it's irregular watering in autumn. Anyone else?", ["camellia", "budrop", "help"]),
    ("flowers", "Wildflower patch for pollinators", "Converted 4 m² of lawn into a wildflower patch. The bees came the first week.", ["wildflowers", "pollinators", "rewilding"]),
    ("trees-shrubs", "When to prune a fig tree?", "My fig tree is getting huge. Prune now in late autumn or wait until the end of winter?", ["fig", "pruning", "help"]),
    ("trees-shrubs", "Olive harvest done!", "Picked 180 kg this year at the family grove. Taking them to the mill on Saturday. Smells amazing.", ["olives", "harvest", "oliveoil"]),
    ("trees-shrubs", "Bonsai wiring basics", "Wire at 45°, never cross wires, and check every few weeks so it doesn't bite into the bark.", ["bonsai", "wiring", "tips"]),
    ("trees-shrubs", "Planting bare-root trees this season", "Winter is the best time to plant fruit trees bare-root. Cheaper, more choice, and they establish before summer.", ["fruittrees", "bareroot", "winter"]),
    ("trees-shrubs", "Hedge for a small garden?", "Need privacy but don't want a 3 m monster. Thinking pittosporum or eleagnus. Opinions?", ["hedge", "privacy", "advice"]),
    ("pests-diseases", "Fungus gnats: what finally worked", "Yellow sticky traps + let soil dry between waterings + a layer of sand on top. Gone in 3 weeks.", ["fungusgnats", "pests", "solved"]),
    ("pests-diseases", "Thrips on my monstera, help", "Silvery patches and tiny black dots under the leaves. Showered it, sprayed neem. What else?", ["thrips", "monstera", "help"]),
    ("pests-diseases", "Neem oil: how I use it", "5 ml neem + 2 ml dish soap per litre of warm water. Spray at night, every 7 days for a month.", ["neem", "organic", "pests"]),
    ("pests-diseases", "Scale insects on my lemon tree", "Brown bumps on the stems and sticky leaves. Scraping them off with a toothbrush, one by one...", ["scale", "citrus", "pests"]),
    ("pests-diseases", "Root rot: the smell test", "If the soil smells like a swamp, unpot immediately. Cut off the mushy roots, fresh mix, smaller pot.", ["rootrot", "rescue", "tips"]),
    ("pests-diseases", "Ladybugs for aphids, worth it?", "Thinking of buying ladybug larvae for my greenhouse. Has anyone in Portugal tried it?", ["ladybugs", "biocontrol", "aphids"]),
    ("plant-id", "Mystery plant from my grandmother's garden", "Long strappy leaves, blue flowers in summer, grows in clumps. Agapanthus?", ["plantid", "mystery", "garden"]),
    ("plant-id", "What is this weed with yellow flowers?", "Popping up everywhere in my lawn right now. Three-part leaves, small yellow flowers. Clover?", ["plantid", "weeds", "lawn"]),
    ("plant-id", "Is this a pothos or a philodendron?", "Heart-shaped leaves, trailing. The shop label just said 'tropical plant'.", ["plantid", "pothos", "philodendron"]),
    ("plant-id", "Succulent ID please", "Grey-blue rosette, powdery leaves, pink edges in the sun. Echeveria or graptoveria?", ["plantid", "succulents", "echeveria"]),
    ("plant-id", "Tree in Parque da Cidade?", "Huge tree with peeling bark near the lake, leaves like a maple. Plane tree?", ["plantid", "trees", "porto"]),
    ("plant-id", "Found at the Bolhão market", "Bought a plant labelled 'planta da sorte'. Round thick leaves. Is it a jade or a portulacaria?", ["plantid", "market", "succulents"]),
]

COMMENTS = {
    "_any": [
        "Beautiful! 😍", "Love this!", "Goals.", "So healthy!", "Wow, great job!", "This made my day 🌱",
        "Saving this for later.", "Mine never looks this good haha", "Gorgeous colours.", "Amazing!",
        "Thanks for sharing!", "Where did you get it?", "How long have you had it?", "Stunning.",
        "I need this in my life.", "Incredible growth!", "Following for updates!", "Very helpful, thanks.",
        "This is exactly what I needed today.", "Love the community here 💚",
    ],
    "houseplants": [
        "What soil mix do you use?", "Which window is it in?", "Mine is doing the same, glad I'm not alone.",
        "Do you mist it?", "Aroids are the best.", "Try a moss pole, it'll get even bigger leaves.",
        "I'd love a cutting if you ever prune it!", "How often do you fertilise?",
    ],
    "succulents": [
        "That colour! Full sun?", "Gritty mix is the way.", "Mine got leggy, yours is perfect.",
        "Do you keep them outside in winter?", "Cactus people unite 🌵", "Careful with the water now that it's cold.",
        "Is that from seed? Impressive.", "Love a good rosette.",
    ],
    "vegetables-herbs": [
        "Nothing beats homegrown.", "What variety is it?", "My basil says hi from the kitchen.",
        "Do you use any fertiliser?", "Pesto time!", "Jealous of your harvest.",
        "Companion planting tip: basil next to tomatoes!", "How much space do you have?",
    ],
    "flowers": [
        "Such a gorgeous bloom.", "The scent must be amazing.", "My balcony needs this.",
        "Do you deadhead them?", "Pollinators must love it.", "Classic Porto garden vibes.",
        "What fertiliser do you use for flowers?", "Bees approve 🐝",
    ],
    "trees-shrubs": [
        "That trunk is incredible.", "How old is it?", "Autumn colours are the best.",
        "When do you prune it?", "Bonsai is such a patient art.", "I want a tree like this in my garden.",
        "Is it in a pot or in the ground?", "Look at that canopy.",
    ],
    "care-tips": [
        "Great tip, thank you!", "This works for me too.", "I'll try this tomorrow.",
        "Wish I'd known this last year.", "Does this work for succulents too?", "Bookmarking this.",
        "My plants thank you.", "Finally someone explains it simply.",
    ],
    "pests-diseases": [
        "Isolate it from your other plants!", "Neem oil worked for me.", "Ugh, I had the same last month.",
        "Check the undersides of the leaves too.", "Yellow sticky traps help a lot.",
        "Try a shower and some insecticidal soap.", "Good luck, keep us posted!", "This is so useful, thanks.",
    ],
    "plant-id": [
        "Looks like a peperomia to me.", "I think that's right!", "Try Google Lens, but I'd say you're right.",
        "Pretty sure that's it.", "Could also be a hybrid.", "Hmm, the leaves look a bit different. Maybe a cultivar?",
        "Yes! I have the same one.", "Plant ID posts are my favourite 😄",
    ],
}

AUTHOR_REPLIES = [
    "Thank you! 😊", "Thanks!! It took a while.", "Thanks! Happy to share a cutting.", "Haha thank you!",
    "Bright indirect light and patience!", "Thanks, will post an update soon.", "Yes! Exactly.",
    "Good idea, I'll try that.", "Thanks for the tip!", "Appreciate it 💚",
]

LIST_NAMES = [
    "Want to grow", "Wishlist", "Care tips", "Pest SOS", "Succulent goals", "Balcony ideas", "Inspiration",
    "Garden plans 2027", "Plant ID", "Saved for later", "Orchid notes", "Herb garden", "Favourites", "Aroid dreams",
]

SHARE_BODIES = [
    "Look at this!", "Thought of you 😄", "This is the one I told you about", "Your plant needs this tip",
    "We need this for the balcony", None, None, "Same problem as yours?", "Haha this is so you",
]

# Conversations: alternating lines between two people (first line = first person)
CONVERSATIONS = [
    ["Hi! Saw your pilea post, do you still have pups?", "Yes! I have three. Want one?", "Yes please! I can trade a pothos cutting", "Deal. Meet at Bolhão on Saturday?", "Perfect, around 11?", "See you there 🌱"],
    ["Hey, what soil do you use for your echeverias?", "Half pumice, half cactus mix", "Where do you buy pumice in Porto?", "There's a garden shop near Boavista, or online", "Thanks!!"],
    ["Your monstera is huge, how old is it?", "About 4 years! Started from a single node", "No way. Mine is 2 and has 3 leaves 😅", "Give it a moss pole and more light, it'll take off"],
    ["Are you going to the plant fair in Gaia next weekend?", "I didn't know there was one!", "Saturday at the Jardim do Morro, 10 to 18h", "I'm in. Bringing an empty backpack 😂", "Same haha"],
    ["Hi Lucas, quick question about thrips", "Sure, what's up?", "Is neem enough or do I need something stronger?", "Neem + showering weekly for a month usually works. Isolate it!", "Will do, thanks a lot"],
    ["Can you plant-sit for me from 20 to 27 December?", "Of course! How many plants this time?", "Only 25 haha", "Ok send me the list with watering notes 😄"],
    ["Loved your olive harvest post!", "Thanks! Want some oil when it's ready?", "Would love that!", "I'll bring a bottle to Porto in January"],
    ["Do you know what's eating my basil?", "Send me a photo of the leaves", "Little holes everywhere and some black dots", "Probably flea beetles or caterpillars. Check at night with a torch"],
    ["Hey! Welcome to UPlants 👋", "Thanks! Still learning how everything works", "Set your interests in the profile, the feed gets much better", "Oh nice, didn't see that"],
    ["How did you get your orchid to rebloom?", "Cooler nights in autumn, around 15°C, for a few weeks", "I'll move it to the spare room then", "Good luck! Takes 2-3 months to see the spike"],
    ["Want to start a seed swap group?", "Yes!! I have loads of tomato and pepper seeds", "I'll make a list on here, we can share posts", "Great idea"],
    ["Your bonsai post inspired me to try one", "Start with a juniper or a ficus, they forgive mistakes", "Ficus it is. Indoors ok?", "Ficus yes, juniper must live outside"],
]
