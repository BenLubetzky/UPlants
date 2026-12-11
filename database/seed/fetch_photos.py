"""Download freely licensed plant photos from Wikimedia Commons for the demo data.

Usage:  python3 fetch_photos.py <out_dir> [key ...]   (keys: re-fetch only those)
        python3 fetch_photos.py <out_dir> --more       (the second wave, for seed_more.py)

Writes <out_dir>/<key>.jpg (1280 px wide) and <out_dir>/photos.json with the credits
(author, licence, source page) that CREDITS.md is generated from.
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "UPlantsDemoSeed/1.0 (university project; https://github.com/BenLubetzky/UPlants)"
API = "https://commons.wikimedia.org/w/api.php"
OK_LICENCES = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? [1-4]\.0)", re.I)
SKIP_TITLE = re.compile(r"herbari|illustration|drawing|map|diagram|köhler|plate|stamp|logo|museum|\.svg|\.png|\.tif", re.I)

# key, category slug, species shown on the post, Commons search terms
PHOTOS = [
    ("monstera", "houseplants", "Monstera deliciosa", "Monstera deliciosa leaf"),
    ("pothos", "houseplants", "Epipremnum aureum", "Epipremnum aureum pothos"),
    ("fiddle_leaf", "houseplants", "Ficus lyrata", "Ficus lyrata"),
    ("snake_plant", "houseplants", "Dracaena trifasciata", "Sansevieria trifasciata"),
    ("peace_lily", "houseplants", "Spathiphyllum wallisii", "Spathiphyllum flower"),
    ("zz_plant", "houseplants", "Zamioculcas zamiifolia", "Zamioculcas zamiifolia"),
    ("pilea", "houseplants", "Pilea peperomioides", "Pilea peperomioides"),
    ("spider_plant", "houseplants", "Chlorophytum comosum", "Chlorophytum comosum"),
    ("calathea", "houseplants", "Goeppertia orbifolia", "Calathea orbifolia"),
    ("alocasia", "houseplants", "Alocasia amazonica", "Alocasia amazonica"),
    ("echeveria", "succulents", "Echeveria elegans", "Echeveria elegans"),
    ("aloe", "succulents", "Aloe vera", "Aloe vera plant"),
    ("haworthia", "succulents", "Haworthiopsis attenuata", "Haworthia attenuata"),
    ("jade", "succulents", "Crassula ovata", "Crassula ovata"),
    ("mammillaria", "succulents", "Mammillaria elongata", "Mammillaria flowers"),
    ("lithops", "succulents", "Lithops", "Lithops"),
    ("christmas_cactus", "succulents", "Schlumbergera truncata", "Schlumbergera flower"),
    ("tomato", "vegetables-herbs", "Solanum lycopersicum", "tomato plant fruit garden"),
    ("basil", "vegetables-herbs", "Ocimum basilicum", "Ocimum basilicum plant"),
    ("mint", "vegetables-herbs", "Mentha spicata", "Mentha spicata"),
    ("rosemary", "vegetables-herbs", "Salvia rosmarinus", "Rosmarinus officinalis flowers"),
    ("pepper", "vegetables-herbs", "Capsicum annuum", "Capsicum annuum plant"),
    ("lettuce", "vegetables-herbs", "Lactuca sativa", "lettuce garden"),
    ("orchid", "flowers", "Phalaenopsis", "Phalaenopsis orchid flower"),
    ("rose", "flowers", "Rosa", "Rosa garden flower"),
    ("lavender", "flowers", "Lavandula angustifolia", "Lavandula angustifolia"),
    ("hydrangea", "flowers", "Hydrangea macrophylla", "Hydrangea macrophylla"),
    ("sunflower", "flowers", "Helianthus annuus", "Helianthus annuus field"),
    ("geranium", "flowers", "Pelargonium", "Pelargonium flowers"),
    ("bougainvillea", "flowers", "Bougainvillea glabra", "Bougainvillea"),
    ("japanese_maple", "trees-shrubs", "Acer palmatum", "Acer palmatum autumn"),
    ("olive", "trees-shrubs", "Olea europaea", "Olea europaea tree"),
    ("camellia", "trees-shrubs", "Camellia japonica", "Camellia japonica flower"),
    ("lemon_tree", "trees-shrubs", "Citrus limon", "Citrus limon tree fruit"),
    ("bonsai", "trees-shrubs", "Juniperus procumbens", "juniper bonsai"),
    ("repotting", "care-tips", None, "repotting plant"),
    ("watering", "care-tips", None, "watering potted plants"),
    ("propagation", "care-tips", None, "plant propagation cuttings water"),
    ("aphids", "pests-diseases", None, "aphids rose"),
    ("powdery_mildew", "pests-diseases", None, "powdery mildew leaf"),
    ("mealybug", "pests-diseases", None, "mealybug"),
    ("spider_mite", "pests-diseases", None, "Tetranychus urticae"),
    ("hoya", "plant-id", "Hoya carnosa", "Hoya carnosa flowers"),
    ("peperomia", "plant-id", "Peperomia obtusifolia", "Peperomia obtusifolia"),
    ("oxalis", "plant-id", "Oxalis triangularis", "Oxalis triangularis"),
    ("tradescantia", "plant-id", "Tradescantia zebrina", "Tradescantia zebrina"),
]


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def strip_html(s: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or ""))).strip()


def find(term: str) -> dict | None:
    q = {
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
        "gsrsearch": f"{term} filetype:bitmap", "gsrlimit": "15", "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime|size", "iiurlwidth": "1280",
    }
    data = json.loads(get(API + "?" + urllib.parse.urlencode(q)))
    pages = sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        licence = strip_html(meta.get("LicenseShortName", {}).get("value", ""))
        if ii.get("mime") != "image/jpeg" or SKIP_TITLE.search(p["title"]):
            continue
        if ii.get("width", 0) < 1000 or ii.get("width", 0) < ii.get("height", 0) * 0.6:
            continue
        if not OK_LICENCES.match(licence):
            continue
        return {
            "title": p["title"], "thumb": ii["thumburl"], "page": ii["descriptionurl"],
            "author": strip_html(meta.get("Artist", {}).get("value", "")) or "Unknown",
            "licence": licence,
        }
    return None


def main(out_dir: str, only: list[str], photos: list = PHOTOS) -> None:
    """With keys in `only`, re-fetch just those and keep the rest of photos.json."""
    try:
        with open(f"{out_dir}/photos.json") as f:
            kept = {m["key"]: m for m in json.load(f)} if only else {}
    except FileNotFoundError:
        kept = {}
    for key, slug, species, term in photos:
        if only and key not in only:
            continue
        hit = find(term)
        if not hit:
            print(f"!! no photo for {key} ({term})")
            continue
        with open(f"{out_dir}/{key}.jpg", "wb") as f:
            f.write(get(hit["thumb"]))
        kept[key] = {"key": key, "category": slug, "species": species, **hit}
        print(f"ok {key}: {hit['title']} [{hit['licence']}]")
        time.sleep(0.5)
    with open(f"{out_dir}/photos.json", "w") as f:
        order = [k for k, *_ in photos]
        json.dump(sorted(kept.values(), key=lambda m: order.index(m["key"])), f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    args = sys.argv[2:]
    if "--more" in args:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from seed_content_more import PHOTOS_MORE
        args.remove("--more")
        main(sys.argv[1], args, PHOTOS_MORE)
    else:
        main(sys.argv[1], args)
