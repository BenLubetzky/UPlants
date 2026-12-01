-- 009: keep only the 8 categories from 006. Safe to re-run.
--
-- The database had 4 older categories created in the dashboard before 006
-- ("Vegetable garden", "Herbs", "Pests & diseases", "Tips & tutorials") that overlap
-- with the 006 ones, so the app's category filter showed near-duplicates.
-- A category that still has posts can't be deleted (posts FK is RESTRICT), so this
-- fails safely instead of losing data; user_interests rows go with the category (CASCADE).

delete from public.categories
where slug not in ('houseplants', 'succulents', 'vegetables-herbs', 'flowers',
                   'trees-shrubs', 'care-tips', 'pests-diseases', 'plant-id');

-- Same names and icons as 006 (the older rows had different capitalisation / icons).
update public.categories c
set name = v.name, icon = v.icon
from (values
  ('houseplants',      'Houseplants',        'potted_plant'),
  ('succulents',       'Succulents & Cacti', 'filter_vintage'),
  ('vegetables-herbs', 'Vegetables & Herbs', 'eco'),
  ('flowers',          'Flowers',            'local_florist'),
  ('trees-shrubs',     'Trees & Shrubs',     'park'),
  ('care-tips',        'Care Tips',          'water_drop'),
  ('pests-diseases',   'Pests & Diseases',   'bug_report'),
  ('plant-id',         'Plant ID',           'search')
) as v(slug, name, icon)
where c.slug = v.slug;
