-- Day 02: Seed Data
-- Fictional records for testing the data contract.

INSERT INTO business
    (business_id, name, city, industry, website)
VALUES
    (1,  'Aster Byte Labs',       'Pune',      'Technology',    'https://asterbyte.example'),
    (2,  'Blue Orbit Systems',    'Pune',      'Technology',    'https://blueorbit.example'),
    (3,  'Cedar Cloud Works',     'Mumbai',    'Technology',    'https://cedarcloud.example'),
    (4,  'Delta Logic Studio',    'Nashik',    'Technology',    'https://deltalogic.example'),
    (5,  'Ember Data Services',    'Nagpur',    'Technology',    'https://emberdata.example'),
    (6,  'Frost Pixel Tech',      'Kolhapur',  'Technology',    'https://frostpixel.example'),

    (7,  'Green Valley Clinic',   'Pune',      'Healthcare',    'https://greenvalley.example'),
    (8,  'Harbor Health Center',  'Pune',      'Healthcare',    'https://harborhealth.example'),
    (9,  'Indigo Care Group',     'Mumbai',    'Healthcare',    'https://indigocare.example'),
    (10, 'Juniper Medical Hub',   'Nashik',    'Healthcare',    'https://junipermed.example'),
    (11, 'Kite Wellness Clinic',  'Nagpur',    'Healthcare',    'https://kitewellness.example'),
    (12, 'Lumen Family Health',   'Kolhapur',  'Healthcare',    'https://lumenhealth.example'),

    (13, 'Maple Learning House',  'Pune',      'Education',     'https://maplelearn.example'),
    (14, 'Northstar Academy',     'Pune',      'Education',     'https://northstar.example'),
    (15, 'Oak Bridge Institute', 'Mumbai',    'Education',     'https://oakbridge.example'),
    (16, 'Pioneer Study Center',  'Nashik',    'Education',     'https://pioneerstudy.example'),
    (17, 'Quartz Skill School',   'Nagpur',    'Education',     'https://quartzskills.example'),
    (18, 'Riverstone Tutorials',  'Kolhapur',  'Education',     'https://riverstone.example'),

    (19, 'Silver Leaf Stores',   'Pune',      'Retail',        'https://silverleaf.example'),
    (20, 'Terra Market Place',   'Pune',      'Retail',        'https://terramarket.example'),
    (21, 'Urban Basket Shop',    'Mumbai',    'Retail',        'https://urbanbasket.example'),
    (22, 'Velvet Corner Goods', 'Nashik',    'Retail',        'https://velvetcorner.example'),
    (23, 'Willow Street Mart',  'Nagpur',    'Retail',        'https://willowmart.example'),
    (24, 'Yellow Door Retail',  'Kolhapur',  'Retail',        'https://yellowdoor.example'),

    (25, 'Zenith Metal Works',  'Pune',      'Manufacturing', 'https://zenithmetal.example'),
    (26, 'Atlas Craft Factory', 'Pune',      'Manufacturing', 'https://atlascraft.example'),
    (27, 'Beacon Parts Co',    'Mumbai',    'Manufacturing', 'https://beaconparts.example'),
    (28, 'Copper Ridge Tools', 'Nashik',    'Manufacturing', NULL),
    (29, 'Evergreen Components','Nagpur',    'Manufacturing', 'https://evergreen.example'),
    (30, 'Foundry Lane Goods', 'Kolhapur',  'Manufacturing', 'https://foundrylane.example');

-- One initial source observation per business.
INSERT INTO source_observation
    (business_id, source_name, observed_at)
SELECT
    business_id,
    CASE
        WHEN business_id % 4 = 0 THEN 'Business Directory'
        WHEN business_id % 4 = 1 THEN 'Company Website'
        WHEN business_id % 4 = 2 THEN 'Sample Registry'
        ELSE 'Test Survey'
    END,
    TIMESTAMP '2026-12-08 10:00:00'
FROM business
ORDER BY business_id;
