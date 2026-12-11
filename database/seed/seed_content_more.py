"""Second wave of demo content, added on top of the first by seed_more.py (English, like the app's UI).

Same formats as seed_content.py. Kept apart so `seed.py run` still builds exactly the first wave.
"""

# username, display name, bio, interests (category slugs), activity weight
USERS_MORE = [
    ("helena.horta", "Helena Matos", "Rooftop vegetable garden in Lisbon. Compost evangelist.", ["vegetables-herbs", "care-tips"], 2),
    ("bruno_cactus", "Bruno Vieira", "Opuntias and agaves under the Alentejo sun.", ["succulents", "trees-shrubs"], 2),
    ("clara.fetos", "Clara Nunes", "Ferns, mosses and anything that loves shade.", ["houseplants", "plant-id"], 2),
    ("nuno.pomar", "Nuno Barbosa", "Small orchard in Viseu: apples, figs and persimmons.", ["trees-shrubs", "pests-diseases", "vegetables-herbs"], 2),
    ("joana_varanda", "Joana Correia", "Tiny balcony, big dreams. Flowers in every corner.", ["flowers", "care-tips"], 2),
    ("ricardo.aroids", "Ricardo Faria", "Philodendron collector. Ask me about variegation.", ["houseplants", "care-tips"], 3),
    ("laura_in_braga", "Laura Mendes", "Primary teacher in Braga. Growing herbs with my class.", ["vegetables-herbs", "flowers"], 1),
    ("hugo.botanico", "Hugo Cunha", "Botanist. Big fan of native Portuguese flora.", ["plant-id", "trees-shrubs", "flowers"], 2),
    ("sara.begonias", "Sara Lima", "Begonias and other spotty leaves.", ["houseplants", "plant-id"], 1),
    ("tomas_horta", "Tomás Machado", "First vegetable patch this year. All help welcome!", ["vegetables-herbs", "pests-diseases", "care-tips"], 1),
    ("lena_from_berlin", "Lena Schmidt", "Erasmus in Porto. Missing my plants back home.", ["houseplants", "succulents"], 1),
    ("vasco.quinta", "Vasco Ramos", "Gardener at a quinta in the Douro valley.", ["trees-shrubs", "flowers", "pests-diseases"], 2),
    ("patricia.kokedama", "Patrícia Freitas", "Succulent arrangements and kokedamas.", ["succulents", "care-tips"], 1),
    ("marco_bonsai", "Marco Antunes", "Olive and cork oak bonsai, collected from the wild.", ["trees-shrubs", "care-tips"], 1),
    ("catarina.plantdoc", "Catarina Sá", "Agronomy student. Diagnosing sad plants for free.", ["pests-diseases", "care-tips", "plant-id"], 2),
]

# key, category slug, species shown on the post, Commons search terms (used by fetch_photos.py --more)
PHOTOS_MORE = [
    ("heartleaf_philodendron", "houseplants", "Philodendron hederaceum", "Philodendron hederaceum"),
    ("rubber_plant", "houseplants", "Ficus elastica", "Ficus elastica leaves"),
    ("maranta", "houseplants", "Maranta leuconeura", "Maranta leuconeura"),
    ("boston_fern", "houseplants", "Nephrolepis exaltata", "Nephrolepis exaltata"),
    ("begonia_maculata", "houseplants", "Begonia maculata", "Begonia maculata"),
    ("aglaonema", "houseplants", "Aglaonema commutatum", "Aglaonema"),
    ("opuntia", "succulents", "Opuntia ficus-indica", "Opuntia ficus-indica"),
    ("agave", "succulents", "Agave americana", "Agave americana"),
    ("burros_tail", "succulents", "Sedum morganianum", "Sedum morganianum"),
    ("kalanchoe", "succulents", "Kalanchoe pumila", "Kalanchoe flowers"),
    ("thyme", "vegetables-herbs", "Thymus vulgaris", "Thymus vulgaris"),
    ("strawberry", "vegetables-herbs", "Fragaria × ananassa", "strawberry plant fruit"),
    ("courgette", "vegetables-herbs", "Cucurbita pepo", "zucchini plant flower"),
    ("kale", "vegetables-herbs", "Brassica oleracea var. sabellica", "Brassica oleracea kale"),
    ("dahlia", "flowers", "Dahlia", "Dahlia flower"),
    ("cosmos", "flowers", "Cosmos bipinnatus", "Cosmos bipinnatus"),
    ("calla_lily", "flowers", "Zantedeschia aethiopica", "Zantedeschia aethiopica"),
    ("hibiscus", "flowers", "Hibiscus rosa-sinensis", "Hibiscus rosa-sinensis flower"),
    ("fig_tree", "trees-shrubs", "Ficus carica", "Ficus carica fruit tree"),
    ("cherry_blossom", "trees-shrubs", "Prunus serrulata", "Prunus serrulata blossom"),
    ("cork_oak", "trees-shrubs", "Quercus suber", "cork oak trunk"),
    ("jacaranda", "trees-shrubs", "Jacaranda mimosifolia", "Jacaranda mimosifolia"),
    ("seedlings", "care-tips", None, "tomato seedlings"),
    ("compost", "care-tips", None, "compost bin garden"),
    ("snail", "pests-diseases", None, "Cornu aspersum"),
    ("whitefly", "pests-diseases", None, "whitefly"),
    ("bird_of_paradise", "plant-id", "Strelitzia reginae", "Strelitzia reginae"),
    ("clivia", "plant-id", "Clivia miniata", "Clivia miniata"),
]

# photo key -> (title, description, tags, live?)
PHOTO_POSTS_MORE = {
    "heartleaf_philodendron": ("Heartleaf philodendron, one year of growth", "Bought it as a 4-leaf pot last December. Now it frames the whole bookshelf. Easiest plant I own.", ["philodendron", "trailing", "easycare"], False),
    "rubber_plant": ("Rubber plant leaves after a wipe", "Dusted every leaf this morning and the shine is unreal. The new leaf sheath is bright red, so another one is coming.", ["ficus", "rubberplant", "newleaf"], False),
    "maranta": ("Maranta pattern up close", "Those red veins! It folds its leaves every evening like it's going to sleep.", ["maranta", "prayerplant", "patterns"], True),
    "boston_fern": ("Boston fern in the bathroom", "Moved it next to the shower and it finally stopped dropping leaflets everywhere. Humidity is everything for ferns.", ["fern", "humidity", "bathroom"], False),
    "begonia_maculata": ("Polka dot begonia is flowering", "Didn't even know they flowered. White flowers hanging under those spotty leaves.", ["begonia", "polkadot", "flowers"], False),
    "aglaonema": ("Aglaonema for the darkest corner", "This one sits two metres from a north window and still pushes new leaves. Recommended for offices.", ["aglaonema", "lowlight", "office"], False),
    "opuntia": ("Prickly pears ripening in Évora", "Wild opuntias along the road, fruit turning red. Use gloves, the tiny spines are the worst.", ["opuntia", "cactus", "alentejo"], True),
    "agave": ("Agave by the sea", "Massive agave on the cliffs near Peniche. They take decades to flower and then the rosette dies.", ["agave", "succulents", "coast"], True),
    "burros_tail": ("Burro's tail finally trailing", "Three years from a handful of fallen leaves. Don't touch it, every leaf falls off if you look at it wrong.", ["sedum", "trailing", "propagation"], False),
    "kalanchoe": ("Kalanchoe pumila in bloom", "Silvery powdery leaves and pink flowers. Lives on my sunniest windowsill and asks for almost nothing.", ["kalanchoe", "succulents", "flowers"], False),
    "thyme": ("Thyme in full bloom", "The bees love it more than I do. Cutting it back after flowering keeps it from going woody.", ["thyme", "herbs", "pollinators"], True),
    "strawberry": ("First strawberries from the balcony", "Grown in a hanging pot. Only eight berries but they were the sweetest I've ever had.", ["strawberries", "balcony", "harvest"], False),
    "courgette": ("Courgette flowers for dinner", "Picked the male flowers this morning, stuffing them with ricotta tonight. Leave the females for the courgettes!", ["courgette", "flowers", "cooking"], False),
    "kale": ("Ornamental kale went to flower", "Left it in the bed over winter and in spring it shot up into yellow flowers. The bees loved it, so no regrets.", ["kale", "bolting", "brassicas"], False),
    "dahlia": ("Dahlia season is over, lifting tubers", "Last bloom before I dig up the tubers and store them in dry sand until April.", ["dahlia", "tubers", "flowers"], False),
    "cosmos": ("Cosmos from a 1 euro seed packet", "Sowed straight in the ground in April. Flowers from July to November. Best value plant ever.", ["cosmos", "seeds", "cottagegarden"], True),
    "calla_lily": ("Calla lilies by the stream", "Growing wild along a stream near Sintra. They love wet feet.", ["calla", "zantedeschia", "wild"], True),
    "hibiscus": ("Hibiscus still flowering in December", "South-facing wall in Funchal, never stops. Each flower lasts only one day though.", ["hibiscus", "tropical", "madeira"], False),
    "fig_tree": ("Late figs from the old tree", "My grandfather planted this fig in the 70s. Still giving the last figs in October.", ["fig", "fruittrees", "harvest"], True),
    "cherry_blossom": ("Cherry blossom memories", "Throwback to spring at the Jardim Botânico. Counting the days until March.", ["cherryblossom", "prunus", "spring"], False),
    "cork_oak": ("Slice of an old cork oak", "From a tree that fell at the quinta. That thick outer ring is the cork, harvested every nine years.", ["corkoak", "montado", "portugal"], False),
    "jacaranda": ("Lisbon in purple", "Jacarandas in Avenida D. Carlos I. Every year I forget how purple the city gets.", ["jacaranda", "lisbon", "streettrees"], True),
    "seedlings": ("Tomato seedlings planted out", "Hardened them off for a week and planted them out today. Burying the stem deeper gives more roots.", ["seedlings", "tomatoes", "plantingout"], True),
    "compost": ("Compost bin after one year", "Kitchen scraps + dry leaves, turned every two weeks. Black gold for the vegetable beds.", ["compost", "soil", "organic"], False),
    "snail": ("The night shift", "Went out with a torch at 11pm. Thirty snails on the lettuce. Beer traps going in tomorrow.", ["snails", "slugs", "pests"], True),
    "whitefly": ("Whitefly on the tomatoes", "Shake the plant and a white cloud flies up. Yellow sticky traps and a weekly soap spray for now.", ["whitefly", "tomatoes", "pests"], False),
    "bird_of_paradise": ("Is this a bird of paradise?", "Found at a garden centre with no label. Orange and blue flowers that look like a bird's head.", ["plantid", "strelitzia", "help"], False),
    "clivia": ("What's this orange flower in the shade?", "Under the trees at my aunt's house. Dark strappy leaves, flowers in winter.", ["plantid", "shade", "help"], True),
}

# A few posts only make sense with a given author
AUTHOR_HINTS_MORE = {
    "opuntia": "bruno_cactus", "agave": "bruno_cactus", "fig_tree": "nuno.pomar", "cork_oak": "hugo.botanico",
    "compost": "helena.horta", "begonia_maculata": "sara.begonias", "heartleaf_philodendron": "ricardo.aroids",
    "boston_fern": "clara.fetos", "snail": "tomas_horta", "Persimmons: astringent or not?": "nuno.pomar",
    "Native plants for a dry garden": "hugo.botanico", "Kokedama how-to": "patricia.kokedama",
    "Collected my first yamadori olive": "marco_bonsai", "Variegation is not a disease": "ricardo.aroids",
    "Herbs with 25 kids": "laura_in_braga", "Douro quinta: pruning the vines": "vasco.quinta",
}

# category slug, title, description, tags
TEXT_POSTS_MORE = [
    ("care-tips", "Repotting checklist", "Pot only 2-3 cm bigger, fresh mix, water once, then leave it alone for a week. Most 'repot shock' is from overwatering after.", ["repotting", "checklist", "tips"]),
    ("care-tips", "Kokedama how-to", "Mix bonsai soil with akadama, wrap the root ball, cover with sheet moss and tie with cotton string. Soak 10 minutes when it feels light.", ["kokedama", "diy", "moss"]),
    ("care-tips", "Light meter apps actually help", "Measured my 'bright' window: 800 lux in December. No wonder my succulents are stretching.", ["light", "lux", "winter"]),
    ("care-tips", "Should I mist my ferns?", "Everyone says mist, but it dries in five minutes. Is a humidifier the only real fix?", ["ferns", "humidity", "help"]),
    ("care-tips", "Pots with or without drainage?", "Unpopular opinion: drainage holes always. A cachepot is fine, but the plant itself needs a hole.", ["pots", "drainage", "opinion"]),
    ("houseplants", "Variegation is not a disease", "White parts have no chlorophyll, so variegated plants grow slower and need more light. Don't panic, it's the cultivar.", ["variegation", "philodendron", "facts"]),
    ("houseplants", "Rubber plant dropping leaves after moving house", "Moved two weeks ago and it lost four lower leaves. Normal adjustment or something worse?", ["ficus", "leafdrop", "help"]),
    ("houseplants", "Ferns that survive a dry apartment", "Bird's nest fern and blue star fern have been the toughest for me. Boston fern only in the bathroom.", ["ferns", "recommendations", "humidity"]),
    ("houseplants", "Bought my first rare plant", "A Philodendron 'Pink Princess' cutting. Wish me luck, and please tell me it won't revert.", ["pinkprincess", "rareplants", "philodendron"]),
    ("succulents", "Agave pups to give away", "My agave threw out a dozen pups. Free to anyone near Évora, bring a box.", ["agave", "pups", "swap"]),
    ("succulents", "Sunburn vs stress colours", "Red and orange tips = happy stress. White or brown crispy patches = sunburn. Acclimatise slowly in spring.", ["succulents", "sunstress", "tips"]),
    ("succulents", "Why do my cactus spines look pale?", "New growth at the top looks yellowish and narrow. Not enough light over winter?", ["cactus", "etiolation", "help"]),
    ("vegetables-herbs", "Planting garlic with my class", "Each kid planted one clove in a pot. Now they check on them every morning before class.", ["garlic", "school", "kids"]),
    ("vegetables-herbs", "Herbs with 25 kids", "Mint, chives and parsley survived. Basil did not survive the weekend without water. Lesson learned!", ["herbs", "school", "kids"]),
    ("vegetables-herbs", "Rooftop wind is brutal", "Lost two tomato plants to the wind this summer. Building a windbreak with reed panels for next year.", ["rooftop", "wind", "tomatoes"]),
    ("vegetables-herbs", "Is it too late to sow peas?", "First time growing anything. Can I still sow peas in December in Coimbra?", ["peas", "sowing", "help"]),
    ("flowers", "Overwintering dahlias in Portugal", "In the Porto area you can leave them in the ground with a thick mulch. Further inland, lift them.", ["dahlia", "winter", "tips"]),
    ("flowers", "Balcony flowers that survive the wind", "Lavender, geraniums and gazanias. Everything else shredded on my 7th floor balcony.", ["balcony", "wind", "recommendations"]),
    ("flowers", "My amaryllis is sprouting", "Planted the bulb three weeks ago and the flower stalk is already 20 cm. Should bloom just before Christmas.", ["amaryllis", "bulbs", "christmas"]),
    ("trees-shrubs", "Persimmons: astringent or not?", "Our 'Rojo Brillante' are ready. Picking them hard and letting them soften indoors. Anyone dries them?", ["persimmon", "harvest", "fruittrees"]),
    ("trees-shrubs", "Douro quinta: pruning the vines", "Pruning season starts after leaf fall. Two buds per spur, and the cuttings go straight to the bonfire.", ["vines", "pruning", "douro"]),
    ("trees-shrubs", "Collected my first yamadori olive", "Old olive stump with permission from the farmer. Big root ball, kept wet, now waiting for spring buds.", ["bonsai", "olive", "yamadori"]),
    ("trees-shrubs", "Native plants for a dry garden", "Rosmaninho, medronheiro, murta and esteva. No watering after the first summer and the bees are happy.", ["nativeplants", "drygarden", "portugal"]),
    ("pests-diseases", "Peach leaf curl: spray now", "Copper spray right after leaf fall and again before the buds open. Once the leaves curl it's too late.", ["peachleafcurl", "fruittrees", "prevention"]),
    ("pests-diseases", "Something is eating my kale at night", "Big holes, no caterpillars in the morning. Slugs?", ["kale", "slugs", "help"]),
    ("pests-diseases", "Spider mites love dry heating", "Since the heating went on my calathea is full of webbing. Showering every week until spring.", ["spidermites", "winter", "calathea"]),
    ("pests-diseases", "Sticky leaves on my orange tree", "Black sooty mould on top of the leaves, ants going up and down. Aphids or scale?", ["citrus", "sootymould", "help"]),
    ("plant-id", "Little blue flowers in the lawn", "Tiny four-petal blue flowers, low creeping stems. Showed up after the rain.", ["plantid", "lawn", "wildflowers"]),
    ("plant-id", "Tree with red berries in the hills", "Strawberry-like red fruits in December, glossy leaves. Seen near Sintra.", ["plantid", "trees", "berries"]),
    ("plant-id", "Which fern is this?", "Found it growing out of an old stone wall in Guimarães. Small leathery fronds.", ["plantid", "ferns", "walls"]),
]

# Extra comments, merged into COMMENTS for this wave
COMMENTS_MORE = {
    "_any": ["This is lovely 🌿", "Saving this one!", "So inspiring.", "Great photo!", "Can't wait to try this.", "Brilliant, thanks!"],
    "houseplants": ["How fast does it grow?", "That shine is incredible.", "Mine sulks in winter too.", "Ferns are so dramatic haha"],
    "succulents": ["Free pups? Count me in!", "Gloves are a must with opuntias 😅", "Those colours!", "Less water than you think."],
    "vegetables-herbs": ["Kids + plants = best combo.", "Did you start from seed?", "Rooftop gardens are the future.", "Peas are pretty forgiving, go for it!"],
    "flowers": ["What a colour!", "Dahlias are the best value flowers.", "My balcony is jealous.", "Wow, still blooming in December!"],
    "trees-shrubs": ["Love seeing native plants.", "That's a beautiful old tree.", "Yamadori is such an adventure.", "Persimmons are my favourite fruit."],
    "care-tips": ["Great checklist, thanks.", "Didn't know that!", "Totally agree about drainage.", "Saving this for spring."],
    "pests-diseases": ["Beer traps work!", "Check under the leaves at night.", "Copper spray saved my peach tree.", "Ugh, the ants farm them."],
    "plant-id": ["That's a Strelitzia!", "Looks like a Clivia to me.", "Arbutus unedo! Medronheiro.", "Could be a speedwell (Veronica)."],
}

AUTHOR_REPLIES_MORE = ["Thanks a lot! 🌱", "Glad it helps!", "Will keep you posted.", "Exactly what I thought, thanks!"]

# Conversations of the new users: alternating lines (first line = the new user)
CONVERSATIONS_MORE = [
    ["Hi! I'm new here, saw your monstera posts", "Welcome! Ask anything 😊", "What light does yours get?", "East window, about a metre away", "Thanks, moving mine tonight"],
    ["Hey, are the agave pups still available?", "Yes! How many do you want?", "Two would be perfect", "Come by on Sunday, I'll leave them ready"],
    ["Your compost post convinced me", "Yay! Start with a small bin, it's easy", "Brown to green ratio?", "About 2 to 1. Dry leaves and cardboard are perfect"],
    ["Could you help me ID a plant from my aunt's garden?", "Sure, post it with the plant-id category", "Done! It's the orange one under the trees", "That's a Clivia miniata. Lovely plant"],
    ["Do you sell bonsai pots?", "No, but there's a great shop in Coimbra", "Can you send me the name?", "Sending it now"],
    ["Any tips for slugs?", "Beer traps and a torch walk at night", "Ok, the torch walk sounds fun 😂", "Bring gloves!"],
]
