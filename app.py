import os
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Mock Database of European Destinations
DESTINATIONS = {
    "copenhagen": {
        "city": "Copenhagen",
        "country": "Denmark",
        "lat": 55.6761,
        "lon": 12.5683,
        "currency": "DKK",
        "currency_symbol": "kr.",
        "exchange_rate_to_eur": 0.134, # 1 DKK = 0.134 EUR
        "card_preferred": True,
        "card_info": "Denmark is almost entirely cashless. From high-end restaurants to street hotdog stands (Pølsevogne) and public restrooms, cards are accepted everywhere. Carrying cash is not recommended, and some businesses do not accept cash after 8 PM.",
        "cash_suggested_per_day_eur": 0,
        "local_transit": {
            "system_name": "DOT (Metro, S-train, Buses)",
            "single_ticket": "24 DKK (€3.20) for 2 zones (covers city center and airport transfers in 3 zones for 36 DKK).",
            "two_person_ticket": "48 DKK (€6.40) for 2 zones. Buy two separate single tickets or use the DOT Mobilbilletter app.",
            "family_pass": "DOT City Pass Small (24 hrs) covers unlimited travel in Zones 1-4 for 90 DKK (€12.00) per adult. One paying adult can bring up to two children under 12 years of age for free.",
            "kids_ticket": "12 DKK (€1.60) for kids under 16 years. Children under 12 travel free when accompanied by a fare-paying adult.",
            "transit_pass_info": "Buy a 'City Pass Small' (available for 24, 48, 72, 96, or 120 hours) directly via the DOT app or at ticket machines. It is valid for the Metro, S-trains, and buses."
        },
        "accommodations": [
            {"type": "Hotel", "name": "Nimb Hotel", "desc": "A luxury Moorish-style palace inside Tivoli Gardens.", "price": "€500/night", "price_val": 500, "budget_level": "high", "lat": 55.6728, "lon": 12.5670},
            {"type": "Hotel", "name": "CitizenM Rådhuspladsen", "desc": "Modern, trendy, art-filled rooms near City Hall.", "price": "€160/night", "price_val": 160, "budget_level": "medium", "lat": 55.6762, "lon": 12.5688},
            {"type": "Airbnb", "name": "Canalfront Nyhavn Flat", "desc": "Cozy historical apartment with views of the colorful docks.", "price": "€180/night", "price_val": 180, "budget_level": "medium", "lat": 55.6796, "lon": 12.5890},
            {"type": "Airbnb", "name": "Vesterbro Loft", "desc": "Industrial-style loft in the trendy meatpacking district.", "price": "€130/night", "price_val": 130, "budget_level": "low", "lat": 55.6685, "lon": 12.5510}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Noma 2.0", "desc": "World-famous 3-Michelin-star restaurant focused on Nordic cuisine.", "price": "€€€€", "price_val": 4, "budget_level": "high", "lat": 55.6828, "lon": 12.6105},
            {"type": "Restaurant", "name": "Høst", "desc": "Award-winning Nordic kitchen with rustic-modern decor.", "price": "€€€", "price_val": 3, "budget_level": "medium", "lat": 55.6837, "lon": 12.5694},
            {"type": "Cafe", "name": "The Coffee Collective", "desc": "Pioneers of light-roasted specialty coffee in Copenhagen.", "price": "€€", "price_val": 1, "budget_level": "low", "lat": 55.6853, "lon": 12.5685},
            {"type": "Cafe", "name": "Atelier September", "desc": "A beautiful cafe famous for avocado toast and visual aesthetics.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 55.6822, "lon": 12.5835}
        ],
        "famous_foods": [
            {"name": "Smørrebrød", "desc": "Traditional Danish open-faced rye bread sandwich topped with pickled herring, cold meats, or eggs.", "best_place": "Restaurant Schønnemann (historic lunch spot operating since 1877)"},
            {"name": "Flæskesteg", "desc": "Crispy Danish roast pork with crackling skin, served with warm spiced red cabbage.", "best_place": "Restaurant Høst (exquisite modern Nordic cooking)"},
            {"name": "Wienerbrød", "desc": "Multi-layered sweet Danish pastry filled with creamy custard, almond paste, or sugar icing.", "best_place": "Sankt Peders Bageri (Copenhagen's oldest bakery, operating since 1652)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "Rosenborg Castle",
                    "desc": "Built in the early 17th century by Christian IV, this Renaissance castle houses Denmark's crown jewels. Its red brick walls, copper spires, and beautiful King's Garden (Kongens Have) reflect the grandeur of the Danish monarchy. Walking through its long halls, you will see tapestries depicting battles and the coronation thrones guarded by silver lions.",
                    "lat": 55.6858, "lon": 12.5772
                },
                {
                    "name": "Nyhavn (New Harbour)",
                    "desc": "Constructed in the late 17th century by King Christian V, Nyhavn was a bustling commercial port where ships from all over the world would dock. Famous author Hans Christian Andersen lived at numbers 18, 20, and 67 at different times. Today, its colorful gabled townhouses and historic wooden ships make it Copenhagen's most iconic landmark.",
                    "lat": 55.6796, "lon": 12.5890
                }
            ],
            "amusement": [
                {
                    "name": "Tivoli Gardens",
                    "desc": "Opened in 1843, Tivoli Gardens is the world's second-oldest operating amusement park. Located in the heart of Copenhagen, it combines beautiful gardens, historic architecture, and pantomime theaters with thrilling roller coasters (including Rutschebanen, a wooden coaster from 1914). It directly inspired Walt Disney's Disneyland.",
                    "lat": 55.6737, "lon": 12.5682
                },
                {
                    "name": "CopenHill (Amager Bakke)",
                    "desc": "Opened in 2019, CopenHill is a futuristic waste-to-energy power plant that doubles as an urban sports center. Designed by Bjarke Ingels Group (BIG), it features a 400-meter artificial ski slope, hiking trails, a running track, and the world's tallest climbing wall (85 meters) on its facade.",
                    "lat": 55.6881, "lon": 12.6214
                },
                {
                    "name": "The Black Diamond (Royal Library)",
                    "desc": "Completed in 1999, this Neo-Modernist extension of the Royal Library is made of black granite from Zimbabwe. Its sharp angles, polished surfaces, and massive glass atrium facing the harbor create an architectural masterpiece that beautifully reflects the water and sky.",
                    "lat": 55.6736, "lon": 12.5828
                }
            ]
        }
    },
    "paris": {
        "city": "Paris",
        "country": "France",
        "lat": 48.8566,
        "lon": 2.3522,
        "currency": "EUR",
        "currency_symbol": "€",
        "exchange_rate_to_eur": 1.0,
        "card_preferred": True,
        "card_info": "Cards are standard in Paris. Visas and Mastercards are accepted in 95% of shops, cafes, and metro machines. However, a small amount of cash (€10–€20 a day) is highly recommended for buying croissants at small local boulangeries, buying souvenirs from street artists along the Seine, or tipping.",
        "cash_suggested_per_day_eur": 15,
        "local_transit": {
            "system_name": "RATP (Métro, RER, Buses)",
            "single_ticket": "Ticket t+ costs €2.15 for a single journey anywhere on the Métro and Zone 1 RER.",
            "two_person_ticket": "€4.30 (buy two Ticket t+). Note that a carnet of 10 digital tickets loaded on a Navigo card is €17.35.",
            "family_pass": "Navigo Easy card can be loaded with tickets. For tourists, the 'Paris Visite' Pass for Zones 1-3 starts at €13.95 per day for adults, giving unlimited travel. A child version (ages 4-11) is available at half price.",
            "kids_ticket": "Children under 4 travel free. Children aged 4 to 11 can get single tickets at a 50% discount (€1.07 each) when loaded in packs of 10 on a Navigo card.",
            "transit_pass_info": "You can purchase a Navigo Easy card for €2 at any ticket window and load it with digital single tickets or day passes. Alternatively, use your smartphone RATP app to purchase and tap."
        },
        "accommodations": [
            {"type": "Hotel", "name": "Hôtel Plaza Athénée", "desc": "Stunning luxury palace famous for its red awnings and Eiffel Tower views.", "price": "€900/night", "price_val": 900, "budget_level": "high", "lat": 48.8665, "lon": 2.3038},
            {"type": "Hotel", "name": "Hotel Caron de Beaumarchais", "desc": "A charming 18th-century style boutique hotel in the Marais district.", "price": "€190/night", "price_val": 190, "budget_level": "medium", "lat": 48.8568, "lon": 2.3582},
            {"type": "Airbnb", "name": "Romantic Marais Studio", "desc": "Chic, cozy loft apartment with exposed wooden beams.", "price": "€140/night", "price_val": 140, "budget_level": "medium", "lat": 48.8584, "lon": 2.3610},
            {"type": "Airbnb", "name": "Montmartre Artist Studio", "desc": "Bright apartment with large windows overlooking Sacré-Cœur streets.", "price": "€110/night", "price_val": 110, "budget_level": "low", "lat": 48.8855, "lon": 2.3392}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Le Comptoir du Relais", "desc": "Famous gourmet bistro serving traditional French fare.", "price": "€€€", "price_val": 3, "budget_level": "high", "lat": 48.8522, "lon": 2.3390},
            {"type": "Restaurant", "name": "Bouillon Chartier", "desc": "Historic late-19th-century dining hall serving classic French dishes at low prices.", "price": "€", "price_val": 1, "budget_level": "low", "lat": 48.8719, "lon": 2.3429},
            {"type": "Cafe", "name": "Café de Flore", "desc": "Iconic art deco cafe once frequented by Hemingway, Sartre, and Picasso.", "price": "€€€", "price_val": 3, "budget_level": "medium", "lat": 48.8542, "lon": 2.3328},
            {"type": "Cafe", "name": "Shakespeare and Company Café", "desc": "Bustling bookstore cafe serving specialty coffee with views of Notre-Dame.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 48.8525, "lon": 2.3475}
        ],
        "famous_foods": [
            {"name": "Croissants & Baguettes", "desc": "Flaky, buttery pastries and fresh, crusty sourdough breads baked daily in neighbourhood boulangeries.", "best_place": "Du Pain et des Idées (artisan bakery in 10th Arr. famous for pistachio escargots)"},
            {"name": "Escargots de Bourgogne", "desc": "Land snails prepared in their shells, baked with a rich garlic, herb, and butter sauce.", "best_place": "L'Escargot Montorgueil (historic restaurant serving escargots since 1832)"},
            {"name": "Coq au Vin", "desc": "Classic French dish of chicken braised slowly in red Burgundy wine, lardons, mushrooms, and herbs.", "best_place": "Le Comptoir du Relais (famous Saint-Germain bistro by chef Yves Camdeborde)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "Eiffel Tower",
                    "desc": "Built by Gustave Eiffel for the 1889 Exposition Universelle to celebrate the centennial of the French Revolution. Standing 330 meters tall, this iron lattice tower was initially criticized by Paris's leading artists and intellectuals who called it an eyesore. It has since become the ultimate global symbol of France and one of the most visited monuments in the world.",
                    "lat": 48.8584, "lon": 2.2945
                },
                {
                    "name": "Sainte-Chapelle",
                    "desc": "A royal chapel built in the Gothic style in the 1240s by King Louis IX (Saint Louis) to house his collection of Passion Relics, including Christ's Crown of Thorns. It is renowned for its breathtaking 13th-century stained glass windows, which stand 15 meters high and depict 1,113 scenes from the Old and New Testaments.",
                    "lat": 48.8554, "lon": 2.3450
                },
                {
                    "name": "Moulin Rouge & Nightlife of Pigalle",
                    "desc": "Founded in 1889 by Joseph Oller and Charles Zidler, the Moulin Rouge is the spiritual birthplace of the modern can-can dance. Located in the bohemian district of Pigalle at the foot of Montmartre, its iconic red windmill on the roof became an international symbol of Parisian nightlife and cabaret culture.",
                    "lat": 48.8841, "lon": 2.3322
                }
            ],
            "amusement": [
                {
                    "name": "Disneyland Paris",
                    "desc": "Opened on April 12, 1992, as Euro Disney, this world-class entertainment resort in Chessy is Europe's most visited theme park. It features two theme parks (Disneyland Park and Walt Disney Studios Park) containing famous rides like Space Mountain and Big Thunder Mountain, themed hotels, and a entertainment village.",
                    "lat": 48.8722, "lon": 2.7758
                },
                {
                    "name": "Centre Pompidou",
                    "desc": "Designed in the high-tech architectural style by Renzo Piano and Richard Rogers, this cultural complex opened in 1977. Its structural system, electrics, and escalators are color-coded and placed on the building's exterior, leaving massive, flexible exhibition spaces inside to house Europe's largest museum of modern art.",
                    "lat": 48.8606, "lon": 2.3522
                },
                {
                    "name": "La Défense & Grande Arche",
                    "desc": "Completed in 1989 for the bicentennial of the French Revolution, the Grande Arche is a 110-meter hollow cube clad in white Carrara marble. It anchors Paris's futuristic business district, La Défense, which sits on the historic axis extending from the Louvre and the Arc de Triomphe.",
                    "lat": 48.8920, "lon": 2.2361
                }
            ]
        }
    },
    "rome": {
        "city": "Rome",
        "country": "Italy",
        "lat": 41.9028,
        "lon": 12.4964,
        "currency": "EUR",
        "currency_symbol": "€",
        "exchange_rate_to_eur": 1.0,
        "card_preferred": False,
        "card_info": "While card acceptance has grown due to government mandates, cash remains highly useful and appreciated in Rome. Many family-run gelaterias, trattorias, newspaper stands, and street vendors prefer cash. Taxis also frequently claim their card readers are broken. Carry €20–€40 a day.",
        "cash_suggested_per_day_eur": 30,
        "local_transit": {
            "system_name": "ATAC (Metro, Buses, Trams)",
            "single_ticket": "BIT Ticket costs €1.50 and is valid for 100 minutes from validation, allowing one Metro entry and unlimited bus transfers.",
            "two_person_ticket": "€3.00 (two BIT tickets).",
            "family_pass": "Roma 24H ticket is €7.00 per person. For families, the 'Roma Pass' (48H at €32 or 72H at €52.50) includes free entry to 1-2 major archaeological sites and unlimited transit. There is no special family discount ticket, but children under 10 ride free.",
            "kids_ticket": "Children under 10 travel free on all public transport when accompanied by a paying adult.",
            "transit_pass_info": "Purchase BIT paper tickets at tobacconists (Tabacchi), newsstands, or station machines. You must validate the ticket in the machine upon boarding a bus or tram, or at metro turnstiles."
        },
        "accommodations": [
            {"type": "Hotel", "name": "Hotel de Russie", "desc": "Luxury hotel near Piazza del Popolo with terraced gardens.", "price": "€650/night", "price_val": 650, "budget_level": "high", "lat": 41.9102, "lon": 12.4764},
            {"type": "Hotel", "name": "Hotel Santa Maria", "desc": "Charming converted 16th-century convent in Trastevere.", "price": "€150/night", "price_val": 150, "budget_level": "medium", "lat": 41.8899, "lon": 12.4695},
            {"type": "Airbnb", "name": "Colosseum View Loft", "desc": "Classic apartment with windows framing the arches of the Colosseum.", "price": "€160/night", "price_val": 160, "budget_level": "medium", "lat": 41.8912, "lon": 12.4912},
            {"type": "Airbnb", "name": "Trastevere Penthouse", "desc": "Rooftop terrace apartment nestled in ivy-draped streets.", "price": "€120/night", "price_val": 120, "budget_level": "low", "lat": 41.8890, "lon": 12.4705}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Da Enzo al 29", "desc": "Small, incredibly popular trattoria in Trastevere famous for Carbonara.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 41.8876, "lon": 12.4788},
            {"type": "Restaurant", "name": "Armando al Pantheon", "desc": "Refined Roman dining steps away from the majestic Pantheon.", "price": "€€€", "price_val": 3, "budget_level": "high", "lat": 41.8993, "lon": 12.4768},
            {"type": "Cafe", "name": "Sant' Eustachio il Caffè", "desc": "Legendary coffee shop operating since 1938, famous for its secret wood-roast espresso.", "price": "€", "price_val": 1, "budget_level": "low", "lat": 41.8988, "lon": 12.4749},
            {"type": "Cafe", "name": "Tazza d'Oro", "desc": "Famous espresso bar located right beside the Pantheon, serving rich granita di caffè.", "price": "€", "price_val": 1, "budget_level": "low", "lat": 41.8997, "lon": 12.4770}
        ],
        "famous_foods": [
            {"name": "Rigatoni alla Carbonara", "desc": "Iconic Roman pasta made with crispy guanciale (cured pork cheek), creamy egg yolks, freshly ground pepper, and sharp Pecorino Romano cheese.", "best_place": "Da Enzo al 29 (famous family-run trattoria in Trastevere)"},
            {"name": "Cacio e Pepe", "desc": "Minimalist yet highly flavorful pasta emulsion of starchy pasta water, freshly grated Pecorino Romano, and toasted black pepper.", "best_place": "Felice a Testaccio (historic Roman establishment famous for mixing table-side)"},
            {"name": "Gelato Artisanal", "desc": "Dense, slow-churned Italian ice cream made with higher milk ratio and intense natural flavors, served fresh in local gelaterias.", "best_place": "Frigidarium (gelateria near Piazza Navona offering free dark/white chocolate dip)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "The Colosseum",
                    "desc": "Completed in 80 AD under Emperor Titus, this massive stone amphitheater seated over 50,000 spectators. Known originally as the Flavian Amphitheatre, it was used for gladiatorial contests, animal hunts, dramas, and even mock sea battles. It stands as a testament to Roman architectural engineering and the brutality of ancient Roman entertainment.",
                    "lat": 41.8902, "lon": 12.4922
                },
                {
                    "name": "The Pantheon",
                    "desc": "Built by Marcus Agrippa around 27 BC and rebuilt in its current form by Emperor Hadrian in 126 AD. It is the best-preserved ancient Roman monument, largely due to its continuous use throughout history. The building is renowned for its massive concrete dome, which is still the largest unreinforced concrete dome in the world, with its famous circular opening (oculus) in the center.",
                    "lat": 41.8986, "lon": 12.4769
                }
            ],
            "amusement": [
                {
                    "name": "Cinecittà World",
                    "desc": "Located on the outskirts of Rome, Cinecittà World is a cinema- and television-themed amusement park. Designed by three-time Oscar-winning production designer Dante Ferretti, it features high-tech dark rides, roller coasters, water parks, and immersive sets that allow visitors to experience movie production history.",
                    "lat": 41.7161, "lon": 12.4528
                },
                {
                    "name": "MAXXI Museum",
                    "desc": "Designed by the legendary architect Zaha Hadid and opened in 2010, the National Museum of 21st Century Arts is a striking complex of curved concrete walls, suspended black staircases, and cantilevered volumes. It represents a bold architectural intervention in Rome's historic fabric, dedicated to contemporary creativity.",
                    "lat": 41.9282, "lon": 12.4678
                },
                {
                    "name": "Auditorium Parco della Musica",
                    "desc": "Designed by Italian architect Renzo Piano and opened in 2002, this massive music complex features three giant music halls resembling scarab beetles. Built out of local Roman brick and lead sheeting, the spaces surround an open-air amphitheater that hosts major concerts and cultural events.",
                    "lat": 41.9298, "lon": 12.4749
                }
            ]
        }
    },
    "berlin": {
        "city": "Berlin",
        "country": "Germany",
        "lat": 52.5200,
        "lon": 13.4050,
        "currency": "EUR",
        "currency_symbol": "€",
        "exchange_rate_to_eur": 1.0,
        "card_preferred": False,
        "card_info": "Germany has a strong cultural preference for cash. While major stores, tourist attractions, and supermarkets accept cards, many local bars, cafes, currywurst stands, and small convenience stores (Spätis) display signs saying 'Nur Bargeld' (Cash Only) or require a minimum purchase of €10 for card transactions. Carry €20–€30 a day.",
        "cash_suggested_per_day_eur": 25,
        "local_transit": {
            "system_name": "BVG (U-Bahn, S-Bahn, Buses, Trams)",
            "single_ticket": "Single ticket (Einzelfahrausweis) for Zones AB costs €3.50, valid for 2 hours in one direction.",
            "two_person_ticket": "€7.00 (two single tickets) or buy a 24-Hour Ticket for €9.90 which covers one person.",
            "family_pass": "Small Group 24-Hour Ticket costs €31.00 for up to 5 people traveling together. It pays off if at least 3 people are traveling. Alternatively, adults holding standard 24h tickets can take up to 3 children aged 6-14 for free.",
            "kids_ticket": "Reduced single ticket costs €2.20 for children aged 6 to 14. Children under 6 travel free.",
            "transit_pass_info": "Purchase tickets on the BVG app, or at yellow/red machines at U-Bahn or S-Bahn stations. You MUST validate paper tickets in the red/yellow box on the platform (or inside the bus/tram) before boarding."
        },
        "accommodations": [
            {"type": "Hotel", "name": "Hotel Adlon Kempinski", "desc": "Historic, ultra-luxury hotel situated next to the Brandenburg Gate.", "price": "€450/night", "price_val": 450, "budget_level": "high", "lat": 52.5161, "lon": 13.3798},
            {"type": "Hotel", "name": "Michelberger Hotel", "desc": "Creative, artistic hotel with an industrial vibe in Friedrichshain.", "price": "€120/night", "price_val": 120, "budget_level": "medium", "lat": 52.5052, "lon": 13.4495},
            {"type": "Airbnb", "name": "Prenzlauer Berg Apartment", "desc": "Spacious flat with high ceilings in a peaceful, leafy neighborhood.", "price": "€110/night", "price_val": 110, "budget_level": "medium", "lat": 52.5412, "lon": 13.4180},
            {"type": "Airbnb", "name": "Kreuzberg Canal Flat", "desc": "Loft beside the Landwehr Canal close to popular nightlife spots.", "price": "€95/night", "price_val": 95, "budget_level": "low", "lat": 52.4950, "lon": 13.4280}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Mustafa's Gemüse Kebap", "desc": "World-famous street food stand serving incredible chicken and vegetable döner.", "price": "€", "price_val": 1, "budget_level": "low", "lat": 52.4938, "lon": 13.3888},
            {"type": "Restaurant", "name": "Zur Letzten Instanz", "desc": "Berlin's oldest restaurant (operating since 1621), once hosting Napoleon.", "price": "€€", "price_val": 2, "budget_level": "medium", "lat": 52.5167, "lon": 13.4144},
            {"type": "Cafe", "name": "Bonanza Coffee Roasters", "desc": "Pioneers of the third wave coffee movement in Berlin, with a gorgeous industrial courtyard.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 52.4984, "lon": 13.4299},
            {"type": "Cafe", "name": "Five Elephant Kreuzberg", "desc": "Specialty roastery and cafe, legendary for serving the best cheesecake in Berlin.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 52.4916, "lon": 13.4369}
        ],
        "famous_foods": [
            {"name": "Currywurst", "desc": "Fried pork sausage sliced and slathered in warm curried ketchup, served with French fries (Pommes). The absolute staple Berlin street snack.", "best_place": "Konnopke's Imbiss (under S-Bahn tracks in Prenzlauer Berg, serving since 1930)"},
            {"name": "Döner Kebab", "desc": "Spiced spit-roasted meat shaved into toasted flatbread with red cabbage, lettuce, tomatoes, and dynamic garlic/herb sauces. Popularized in Berlin in the 1970s.", "best_place": "Mustafa's Gemüse Kebap (historic kiosk in Kreuzberg)"},
            {"name": "Berlin Soft Pretzel (Brezel)", "desc": "Large, soft-baked bread loop with a dark glossy crust and white coarse salt crystals, perfect for eating on the move.", "best_place": "Zeit für Brot (famous bakery known for cinnamon buns & warm pretzels)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "Brandenburg Gate",
                    "desc": "Commissioned by King Frederick William II and completed in 1791, this neoclassical triumphal arch was inspired by the Propylaea in Athens. It served as a gateway to the boulevard Unter den Linden. During the Cold War, it stood in the dead zone of the Berlin Wall, representing division; today, it is Germany's national symbol of unity and peace.",
                    "lat": 52.5163, "lon": 13.3777
                },
                {
                    "name": "Reichstag Building",
                    "desc": "Opened in 1894 to house the parliament of the German Empire, this building was severely damaged by a mysterious fire in 1933, which Hitler used as a pretext to suspend civil liberties. Following reunification, it was completely reconstructed with a spectacular, modern glass dome designed by Norman Foster, symbolizing transparency in democratic governance.",
                    "lat": 52.5186, "lon": 13.3762
                }
            ],
            "amusement": [
                {
                    "name": "Berlin Zoological Garden",
                    "desc": "Opened in 1844, this is the oldest zoo in Germany and houses the largest variety of species of any zoo in the world. It features a historic Aquarium and stunning architectural elements like the Elephant Gate (built in 1899 out of red wood and tile), making it a massive family attraction.",
                    "lat": 52.5079, "lon": 13.3378
                },
                {
                    "name": "Futurium",
                    "desc": "Opened in 2019 near the main station, the 'House of Futures' is an exhibition space designed by Richter Musikowski. Its metal-and-glass facade houses interactive exhibitions exploring various scenarios for how humans, technology, and nature can coexist in the future.",
                    "lat": 52.5244, "lon": 13.3725
                },
                {
                    "name": "Sony Center Potsdamer Platz",
                    "desc": "Completed in 2000, this striking complex features a massive steel-and-glass tent roof designed by Helmut Jahn to resemble Japan's Mount Fuji. It stands on the former wasteland where the Berlin Wall once ran, symbolizing the ultra-modern rebirth of reunited Berlin.",
                    "lat": 52.5098, "lon": 13.3732
                }
            ]
        }
    },
    "london": {
        "city": "London",
        "country": "United Kingdom",
        "lat": 51.5074,
        "lon": -0.1278,
        "currency": "GBP",
        "currency_symbol": "£",
        "exchange_rate_to_eur": 1.17, # 1 GBP = 1.17 EUR
        "card_preferred": True,
        "card_info": "London is almost entirely card-based. Contactless card payments (or Apple/Google Pay) are standard on all buses, underground stations, restaurants, and pubs. Some merchants do not accept cash at all. It is recommended to carry 0 GBP cash, but a tiny reserve is optional.",
        "cash_suggested_per_day_eur": 0,
        "local_transit": {
            "system_name": "Transport for London (TfL - Tube, Bus, DLR)",
            "single_ticket": "Single zone 1 paper ticket is £6.70. However, using contactless/Oyster it is only £2.80 (€3.30).",
            "two_person_ticket": "£5.60 (€6.60) using two contactless cards/phones (Tube zone 1).",
            "family_pass": "No group ticket exists, but Oyster/contactless has a daily cap (£8.50 for Zones 1-2). One adult can travel with up to four children under 11 for free on buses and trains.",
            "kids_ticket": "Children under 11 travel completely free on TfL rail services, buses, and tube without a ticket when accompanied by an adult. Kids 11-15 pay half price using a Zip Oyster card.",
            "transit_pass_info": "DO NOT buy paper tickets. Simply tap in and tap out at the yellow readers using a contactless payment card, mobile wallet, or Oyster card. The system automatically calculates the cheapest fare and caps daily charges."
        },
        "accommodations": [
            {"type": "Hotel", "name": "The Savoy", "desc": "World-famous Edwardian luxury hotel on the Strand.", "price": "€550/night", "price_val": 550, "budget_level": "high", "lat": 51.5098, "lon": -0.1200},
            {"type": "Hotel", "name": "The Hoxton Holborn", "desc": "Chic, mid-century retro rooms with lively communal lobbies.", "price": "€180/night", "price_val": 180, "budget_level": "medium", "lat": 51.5173, "lon": -0.1215},
            {"type": "Airbnb", "name": "Notting Hill Garden Flat", "desc": "Bright, pastel-colored apartment near Portobello Market.", "price": "€160/night", "price_val": 160, "budget_level": "medium", "lat": 51.5140, "lon": -0.2030},
            {"type": "Airbnb", "name": "Shoreditch Brick Warehouse", "desc": "Industrial warehouse apartment in the heart of East London.", "price": "€140/night", "price_val": 140, "budget_level": "low", "lat": 51.5240, "lon": -0.0780}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Dishoom Covent Garden", "desc": "Hugely popular restaurant styled like an old Irani cafe in Bombay, famous for black daal.", "price": "€€", "price_val": 2, "budget_level": "medium", "lat": 51.5125, "lon": -0.1264},
            {"type": "Restaurant", "name": "Rules", "desc": "Established in 1798, London's oldest restaurant serving classic British game and pies.", "price": "€€€", "price_val": 4, "budget_level": "high", "lat": 51.5101, "lon": -0.1235},
            {"type": "Cafe", "name": "Monmouth Coffee Company", "desc": "Pioneers of London's specialty coffee, roasting beans since 1978 in Covent Garden.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 51.5137, "lon": -0.1267},
            {"type": "Cafe", "name": "Kaffeine", "desc": "An Australian-style cafe in Fitzrovia serving superb flat whites and pastries.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 51.5186, "lon": -0.1408}
        ],
        "famous_foods": [
            {"name": "Traditional Fish & Chips", "desc": "Deep-fried fresh white fish (cod or haddock) coated in bubbly beer batter, served with hot thick-cut potato chips and mushy peas.", "best_place": "Poppies Fish & Chips (retro award-winning classic in Spitalfields)"},
            {"name": "Full English Breakfast", "desc": "Hearty platter containing British sausages, back bacon, fried eggs, grilled tomatoes, sautéed mushrooms, baked beans, and buttered toast.", "best_place": "The Wolseley (celebrated grand cafe in Piccadilly)"},
            {"name": "Beef Wellington", "desc": "Prime beef fillet wrapped in layers of rich mushroom duxelles, parma ham, and flaky puff pastry casing, baked golden brown.", "best_place": "Savoy Grill by Gordon Ramsay (classic British grill venue)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "Tower of London",
                    "desc": "Founded in 1066 by William the Conqueror as part of the Norman Conquest of England, this historic fortress has served as a royal palace, prison, armory, and menagerie. It holds the Crown Jewels of the United Kingdom and is guarded by the Yeoman Warders ('Beefeaters'). Over its history, it was the execution site for figures like Anne Boleyn and Lady Jane Grey.",
                    "lat": 51.5081, "lon": -0.0759
                },
                {
                    "name": "Westminster Abbey",
                    "desc": "A magnificent Gothic collegiate church where British monarchs have been crowned since William the Conqueror in 1066. It is also the site of 16 royal weddings and houses the 'Poets' Corner,' where literary legends like Geoffrey Chaucer and Charles Dickens are buried, alongside great scientists like Isaac Newton and Stephen Hawking.",
                    "lat": 51.4994, "lon": -0.1273
                }
            ],
            "amusement": [
                {
                    "name": "Thorpe Park Resort",
                    "desc": "Located just southwest of London, Thorpe Park is one of the UK's leading theme parks. Known as a destination for thrill-seekers, it houses record-breaking roller coasters like Stealth (accelerates 0-80 mph in 1.9 seconds), Colossus (featuring 10 inversions), and Hyperia (the UK's tallest roller coaster).",
                    "lat": 51.4056, "lon": -0.5144
                },
                {
                    "name": "The London Eye",
                    "desc": "Opened in 2000 to celebrate the millennium, this massive 135-meter cantilevered observation wheel sits on the South Bank of the River Thames. Designed by Marks Barfield Architects, its high-tech glass capsules offer panoramic 360-degree views of the capital, representing the modern cityscape.",
                    "lat": 51.5033, "lon": -0.1195
                },
                {
                    "name": "The Shard",
                    "desc": "Completed in 2012 and designed by Italian architect Renzo Piano, this 95-story skyscraper is the tallest building in the United Kingdom. Resembling a shard of glass, its neoclassical pyramid structure is wrapped in high-performance glazing panels that reflect the changing skies of London.",
                    "lat": 51.5045, "lon": -0.0865
                }
            ]
        }
    },
    "stockholm": {
        "city": "Stockholm",
        "country": "Sweden",
        "lat": 59.3293,
        "lon": 18.0686,
        "currency": "SEK",
        "currency_symbol": "kr",
        "exchange_rate_to_eur": 0.086, # 1 SEK = 0.086 EUR
        "card_preferred": True,
        "card_info": "Sweden is arguably the world's most cashless society. Many businesses, including buses, museums, cafes, and shops, display 'Endast Kort' (Cards Only) signs. Swedes use Swish (mobile app) or contactless cards for everything. Cash is actively rejected by most retail merchants. Do not withdraw cash.",
        "cash_suggested_per_day_eur": 0,
        "local_transit": {
            "system_name": "SL (Metro, Buses, Commuter Trains)",
            "single_ticket": "Single ticket costs 42 SEK (€3.60) and is valid for 75 minutes.",
            "two_person_ticket": "84 SEK (€7.20) - buy two single tickets via SL card/phone app.",
            "family_pass": "SL 24h ticket costs 175 SEK (€15.00) per adult. Families should note that children up to 11 travel for free when accompanied by a paying adult, and during weekends (Friday noon to Sunday), children up to 19 travel free with a paying adult.",
            "kids_ticket": "Discounted ticket is 26 SEK (€2.20) for young people under 20. Children under 7 travel free.",
            "transit_pass_info": "Simply tap your contactless card (Visa, Mastercard) directly on the glass readers at metro gates or on buses. Fares are charged per ticket, but using the SL App you can buy multi-day cards (24h, 72h, or 30-day)."
        },
        "accommodations": [
            {"type": "Hotel", "name": "Grand Hôtel Stockholm", "desc": "Elite 5-star hotel facing the royal palace with premium waterfront dining.", "price": "€480/night", "price_val": 480, "budget_level": "high", "lat": 59.3298, "lon": 18.0754},
            {"type": "Hotel", "name": "Hobotell", "desc": "Boutique, eco-conscious, design-focused hotel in Brunkebergstorg.", "price": "€130/night", "price_val": 130, "budget_level": "medium", "lat": 59.3308, "lon": 18.0664},
            {"type": "Airbnb", "name": "Gamla Stan Studio", "desc": "Historical apartment with brick arches in Stockholm's old town.", "price": "€140/night", "price_val": 140, "budget_level": "medium", "lat": 59.3252, "lon": 18.0715},
            {"type": "Airbnb", "name": "Södermalm Waterfront Flat", "desc": "Bright apartment with large windows overlooking Lake Mälaren.", "price": "€120/night", "price_val": 120, "budget_level": "low", "lat": 59.3175, "lon": 18.0610}
        ],
        "food_drink": [
            {"type": "Restaurant", "name": "Pelikan", "desc": "Traditional, historic Swedish beer hall in Södermalm serving classics like meatballs.", "price": "€€", "price_val": 2, "budget_level": "medium", "lat": 59.3101, "lon": 18.0772},
            {"type": "Restaurant", "name": "Oaxen Slip", "desc": "Modern Swedish bistro located inside a restored shipyard on Djurgården.", "price": "€€€", "price_val": 3, "budget_level": "high", "lat": 59.3248, "lon": 18.1009},
            {"type": "Cafe", "name": "Johan & Nyström", "desc": "Specialty coffee bar and concepts store, leaders in craft coffee culture.", "price": "€€", "price_val": 2, "budget_level": "low", "lat": 59.3184, "lon": 18.0645},
            {"type": "Cafe", "name": "Fabrique Stenugnsbageri", "desc": "Renowned sourdough bakery famous for its legendary Swedish cardamom buns.", "price": "€", "price_val": 1, "budget_level": "low", "lat": 59.3257, "lon": 18.0699}
        ],
        "famous_foods": [
            {"name": "Svenska Köttbullar", "desc": "Savory Swedish meatballs served in a rich brown cream gravy, accompanied by sweet lingonberry jam, pressed pickled cucumber, and fluffy potato puree.", "best_place": "Restaurant Pelikan (fabulous historic tavern serving meatballs since 1733)"},
            {"name": "Gravlax", "desc": "Cured salmon fillet seasoned with sea salt, sugar, white pepper, and fresh green dill, served thinly sliced with sweet mustard-dill sauce (Hovmästarsås).", "best_place": "Bakfickan (elegant Opera House bistro serving top classical Swedish seafood)"},
            {"name": "Kanelbullar & Kardemummabullar", "desc": "Twisted Swedish yeast buns loaded with butter, ground cinnamon, or warm crushed cardamom pods, sprinkled with pearl sugar.", "best_place": "Fabrique Stenugnsbageri (famous local bakery chain with wood-fired ovens)"}
        ],
        "sights": {
            "historical": [
                {
                    "name": "Vasa Museum",
                    "desc": "Built in the late 20th century to house the world's only intact 17th-century ship. The royal warship Vasa sank in Stockholm's harbor during its maiden voyage in 1628 and lay preserved in the Baltic brackish waters for 333 years. In 1961, it was successfully salvaged, and today it displays over 98% original wood with hundreds of ornate wood carvings.",
                    "lat": 59.3280, "lon": 18.0914
                },
                {
                    "name": "Gamla Stan (The Old Town)",
                    "desc": "Dating back to the 13th century, Gamla Stan is one of Europe's largest and best-preserved medieval city centers. Its winding cobblestone streets, narrow alleyways (including Mårten Trotzigs Gränd, just 90cm wide), and gold-colored historic gabled buildings lead to the grand Royal Palace (Kungliga Slottet).",
                    "lat": 59.3251, "lon": 18.0710
                }
            ],
            "amusement": [
                {
                    "name": "Gröna Lund",
                    "desc": "Founded in 1883, Gröna Lund is Sweden's oldest amusement park, located on the island of Djurgården. It features various thrill rides, historic carousels, and iconic stage venues that host concerts by international and Swedish rock/pop artists during summers.",
                    "lat": 59.3233, "lon": 18.0963
                },
                {
                    "name": "ABBA The Museum",
                    "desc": "Opened in 2013 on Djurgården, this interactive museum celebrates Sweden's greatest pop exports. Using modern holographic and audio-visual displays, it lets visitors step onto the stage with virtual avatars of the band, wear digital replica outfits, and mix tracks, representing Sweden's modern pop music heritage.",
                    "lat": 59.3248, "lon": 18.0965
                },
                {
                    "name": "Stockholm Subway Art Galleries",
                    "desc": "Known as the world's longest art gallery, Stockholm's tunnelbana system spans 110 kilometers, with over 90 of its 100 stations decorated by artists. Stations like T-Centralen and Solna Centrum feature exposed bedrock walls painted in vivid, dramatic colors and patterns, transforming mass transit into public art.",
                    "lat": 59.3301, "lon": 18.0610
                }
            ]
        }
    }
}

ASSISTANT_RESPONSES = {
    "english": {
        "greeting": "Hello! I am your European Travel Assistant. How can I help you explore {city} today?",
        "weather_comment_rain": "The weather forecasts rain! Make sure you carry an umbrella or a waterproof coat.",
        "weather_comment_cold": "It is cold at the destination. Be sure to pack thermal layers, a warm coat, and gloves.",
        "weather_comment_warm": "Warm and sunny weather is expected. Light clothes, sunglasses, and sunblock are recommended.",
        "default_tip": "Be sure to look at the transport guides and verify if cards are accepted at local places!"
    },
    "hindi": {
        "greeting": "नमस्ते! मैं आपका यूरोपीय यात्रा सहायक हूँ। आज {city} की सैर करने में मैं आपकी क्या मदद कर सकता हूँ?",
        "weather_comment_rain": "मौसम विभाग ने बारिश का अनुमान लगाया है! अपने साथ एक छाता या वॉटरप्रूफ कोट ज़रूर रखें।",
        "weather_comment_cold": "गंतव्य पर काफी ठंड है। थर्मल कपड़े, एक गर्म कोट और दस्ताने पैक करना न भूलें।",
        "weather_comment_warm": "गर्म और धूप वाले मौसम की उम्मीद है। हल्के कपड़े, धूप का चश्मा और सनब्लॉक ले जाने की सलाह दी जाती है।",
        "default_tip": "परिवहन गाइड को देखना न भूलें और जांच लें कि स्थानीय स्थानों पर कार्ड स्वीकार किए जाते हैं या नहीं!"
    },
    "dansk": {
        "greeting": "Refined vejrudsigten: Hej! Jeg er din europæiske rejseassistent. Hvordan kan jeg hjælpe dig med at udforske {city} i dag?",
        "weather_comment_rain": "Vejrudsigten lover regn! Sørg for at medbringe en paraply eller en vandtæt jakke.",
        "weather_comment_cold": "Det er koldt på destinationen. Husk at pakke termotøj, en varm frakke og handsker.",
        "weather_comment_warm": "Der forventes varmt og solrigt vejr. Lyst tøj, solbriller og solcreme anbefales.",
        "default_tip": "Husk at tjekke transportguiden og se, om kort accepteres på lokale steder!"
    },
    "swedish": {
        "greeting": "Hej! Jag är din europeiska reseassistent. Hur kan jag hjälpa dig att utforska {city} idag?",
        "weather_comment_rain": "Väderprognosen visar regn! Se till att ta med ett paraply eller en vattentät jacka.",
        "weather_comment_cold": "Det är kallt på destinationen. Glöm inte att packa underställ, en varm kappa och handskar.",
        "weather_comment_warm": "Varmt och soligt väder väntas. Ljusa kläder, solglasögon och solskyddsfaktor rekommenderas.",
        "default_tip": "Glöm inte att kolla transportguiden och se om kort accepteras på lokala ställen!"
    },
    "german": {
        "greeting": "Hallo! Ich bin Ihr europäischer Reiseassistent. Wie kann ich Ihnen heute helfen, {city} zu erkunden?",
        "weather_comment_rain": "Die Wettervorhersage meldet Regen! Bringen Sie unbedingt einen Regenschirm oder einen Regenmantel mit.",
        "weather_comment_cold": "Es ist kalt am Reiseziel. Packen Sie Thermokleidung, einen warmen Mantel und Handschuhe ein.",
        "weather_comment_warm": "Warmes und sonniges Wetter wird erwartet. Leichte Kleidung, Sonnenbrille und Sonnencreme werden empfohlen.",
        "default_tip": "Schauen Sie sich unbedingt die Transportführer an und prüfen Sie, ob an lokalen Orten Karten akzeptiert werden!"
    },
    "spanish": {
        "greeting": "¡Hola! Soy tu asistente de viaje europeo. ¿Cómo te puedo ayudar a explorar {city} hoy?",
        "weather_comment_rain": "¡El pronóstico del tiempo anuncia lluvia! Asegúrate de llevar un paraguas o una chaqueta impermeable.",
        "weather_comment_cold": "Hace frío en tu destino. Asegúrate de empacar ropa térmica, un abrigo abrigado y guantes.",
        "weather_comment_warm": "Se espera un clima cálido y soleado. Se recomiendan prendas ligeras, gafas de sol y protector solar.",
        "default_tip": "¡No olvides revisar las guías de transporte y verificar si se aceptan tarjetas en los comercios locales!"
    },
    "french": {
        "greeting": "Bonjour! Je suis votre assistant de voyage européen. Comment puis-je vous aider à explorer {city} aujourd'hui?",
        "weather_comment_rain": "Les prévisions annoncent de la pluie! Assurez-vous d'apporter un parapluie ou un manteau imperméable.",
        "weather_comment_cold": "Il fait froid à destination. N'oubliez pas d'emporter des vêtements thermiques, un manteau chaud et des gants.",
        "weather_comment_warm": "Un temps chaud et ensoleillé est prévu. Des vêtements légers, des lunettes de soleil et de la crème solaire sont recommandés.",
        "default_tip": "N'oubliez pas de consulter les guides de transport et de vérifier si les cartes sont acceptées localement!"
    }
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/destinations")
def get_destinations():
    # Return a basic list of destination cities and countries
    list_dest = []
    for key, data in DESTINATIONS.items():
        list_dest.append({
            "key": key,
            "city": data["city"],
            "country": data["country"]
        })
    return jsonify(list_dest)

@app.route("/api/plan", methods=["POST"])
def calculate_plan():
    req = request.json
    city_key = req.get("destination", "").lower()
    days = int(req.get("days", 3))
    budget_level = req.get("budget", "medium").lower() # low, medium, high
    
    if city_key not in DESTINATIONS:
        return jsonify({"error": "Destination city not found"}), 404
        
    city_data = DESTINATIONS[city_key]
    
    # Calculate recommended cash based on budget level and city card preference
    base_cash_per_day = city_data["cash_suggested_per_day_eur"]
    
    # Adjust daily cash based on budget level
    if budget_level == "low":
        daily_cash = base_cash_per_day * 0.7
    elif budget_level == "high":
        daily_cash = base_cash_per_day * 1.5
    else:
        daily_cash = base_cash_per_day
        
    total_cash_eur = round(daily_cash * days)
    total_cash_local = round(total_cash_eur / city_data["exchange_rate_to_eur"]) if city_data["exchange_rate_to_eur"] > 0 else 0
    
    # Sort accommodations by price and match budget level
    all_accomm = city_data["accommodations"]
    
    # Sort food & drinks by price_val
    all_food = city_data["food_drink"]
    
    # Filter strategy:
    # High budget: high + medium
    # Medium budget: all (sorted low-to-high)
    # Low budget: low + medium
    if budget_level == "low":
        filtered_accomm = [a for a in all_accomm if a["budget_level"] in ["low", "medium"]]
        filtered_food = [f for f in all_food if f["budget_level"] in ["low", "medium"]]
        filtered_accomm.sort(key=lambda x: x["price_val"])
        filtered_food.sort(key=lambda x: x["price_val"])
    elif budget_level == "high":
        filtered_accomm = [a for a in all_accomm if a["budget_level"] in ["medium", "high"]]
        filtered_food = [f for f in all_food if f["budget_level"] in ["medium", "high"]]
        # Sort descending for luxury prioritisation
        filtered_accomm.sort(key=lambda x: x["price_val"], reverse=True)
        filtered_food.sort(key=lambda x: x["price_val"], reverse=True)
    else:
        filtered_accomm = list(all_accomm)
        filtered_food = list(all_food)
        filtered_accomm.sort(key=lambda x: x["price_val"])
        filtered_food.sort(key=lambda x: x["price_val"])

    response = {
        "city": city_data["city"],
        "country": city_data["country"],
        "lat": city_data["lat"],
        "lon": city_data["lon"],
        "currency": city_data["currency"],
        "currency_symbol": city_data["currency_symbol"],
        "card_preferred": city_data["card_preferred"],
        "card_info": city_data["card_info"],
        "cash_recommendation": {
            "total_eur": total_cash_eur,
            "total_local": total_cash_local,
            "daily_eur": round(daily_cash, 2)
        },
        "local_transit": city_data["local_transit"],
        "accommodations": filtered_accomm,
        "food_drink": filtered_food,
        "sights": city_data["sights"],
        "famous_foods": city_data["famous_foods"]
    }
    return jsonify(response)

@app.route("/api/assistant", methods=["POST"])
def assistant_chat():
    req = request.json
    city_key = req.get("destination", "copenhagen").lower()
    lang = req.get("language", "english").lower()
    query = req.get("query", "").lower()
    weather_state = req.get("weather", "warm") # rain, cold, warm
    
    city_name = DESTINATIONS.get(city_key, {}).get("city", "Copenhagen")
    
    # Select language response bundle
    lang_responses = ASSISTANT_RESPONSES.get(lang, ASSISTANT_RESPONSES["english"])
    
    # Formulate response based on user input keywords
    greeting = lang_responses["greeting"].format(city=city_name)
    
    reply = ""
    
    if not query:
        # Default greeting response
        reply = greeting
    elif "weather" in query or "clothes" in query or "pack" in query:
        if weather_state == "rain":
            reply = lang_responses["weather_comment_rain"]
        elif weather_state == "cold":
            reply = lang_responses["weather_comment_cold"]
        else:
            reply = lang_responses["weather_comment_warm"]
    elif "card" in query or "cash" in query or "money" in query or "pay" in query:
        info = DESTINATIONS.get(city_key, {}).get("card_info", "")
        # Provide translation of details or direct detail
        reply = f"Payment details: {info}"
    elif "metro" in query or "train" in query or "transit" in query or "ticket" in query or "pass" in query:
        transit = DESTINATIONS.get(city_key, {}).get("local_transit", {})
        reply = f"Transit Guide for {city_name}: {transit.get('system_name')}. Single ticket: {transit.get('single_ticket')} Family pass: {transit.get('family_pass')}"
    elif "hotel" in query or "airbnb" in query or "stay" in query:
        accomm = DESTINATIONS.get(city_key, {}).get("accommodations", [])
        list_str = ", ".join([f"{a['name']} ({a['type']}, {a['price']})" for a in accomm])
        reply = f"Here are places to stay in {city_name}: {list_str}."
    elif "restaurant" in query or "cafe" in query or "food" in query or "eat" in query or "coffee" in query:
        fd = DESTINATIONS.get(city_key, {}).get("food_drink", [])
        list_str = ", ".join([f"{f['name']} ({f['type']})" for f in fd])
        reply = f"Great spots to eat/drink in {city_name}: {list_str}."
    elif "place" in query or "visit" in query or "history" in query or "sight" in query or "see" in query:
        sights = DESTINATIONS.get(city_key, {}).get("sights", {})
        hist_names = [s["name"] for s in sights.get("historical", [])]
        amuse_names = [s["name"] for s in sights.get("amusement", [])]
        reply = f"In {city_name}, you can visit Historical landmarks like: {', '.join(hist_names)}. Or Amusement/Modern sights like: {', '.join(amuse_names)}."
    else:
        # Generic response helper
        tip = lang_responses["default_tip"]
        reply = f"I'm here to guide you around {city_name}! {tip} Ask me about sights, local transport, weather/clothing, or payment methods."
        
    return jsonify({
        "reply": reply,
        "language": lang
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
