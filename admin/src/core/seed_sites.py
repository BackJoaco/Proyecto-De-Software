from datetime import date
from src.core.repositories import category_repository, conservation_state_repository, sites_repository, site_history_repository, user_repository, review_repository
from src.core import database as db
from geoalchemy2 import WKTElement


def seed_category():
    print("📂 Creando categorías...")

    categories_data = [
        'Sitio Arqueológico',
        'Arquitectura',
        'Infraestructura'
    ]

    categories = {}
    for cat_name in categories_data:
        category = category_repository.create_category(cat_name)
        categories[cat_name] = category
        print(f"  ✅ Categoría creada: {cat_name}")
    
    return categories, categories_data


def seed_conservation_state():
    print("🔧 Creando estados de conservación...")

    conservation_states_data = [
        {'name': 'Bueno', 'sort_order': 1},
        {'name': 'Regular', 'sort_order': 2},
        {'name': 'Malo', 'sort_order': 3},
    ]

    conservation_states = {}
    for state_data in conservation_states_data:
        state = conservation_state_repository.create_conservation_state(
            state_data['name'],
            state_data['sort_order']
        )
        conservation_states[state_data['name']] = state
        print(f"  ✅ Estado de conservación creado: {state_data['name']}")
    
    return conservation_states, conservation_states_data


def seed_sites():
    print("🏛 Creando sitios históricos...")

    sites_data = [
        # Elemento 1: Casa Rosada (Ejemplo del usuario)
        {
            'name': 'Casa Rosada',
            'short_description': 'Sede del Poder Ejecutivo Nacional y símbolo de la Argentina.',
            'full_description': 'La Casa Rosada es la sede del Poder Ejecutivo de la República Argentina, ubicada en la Plaza de Mayo.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6083,
            'longitude': -58.3712,
            'inauguration_year': 1898,
            'visible': True
        },
        # Elemento 2: Obelisco
        {
            'name': 'Obelisco',
            'short_description': 'Monumento histórico en el cruce de Corrientes y 9 de Julio.',
            'full_description': 'Monumento emblemático de Buenos Aires, inaugurado en 1936, conmemora el cuarto centenario de la fundación de la ciudad.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6037,
            'longitude': -58.3816,
            'inauguration_year': 1936,
            'visible': True
        },
        # Elemento 3: Teatro Colón
        {
            'name': 'Teatro Colón',
            'short_description': 'Uno de los teatros de ópera más importantes del mundo.',
            'full_description': 'Reconocido por su acústica y arquitectura. Sede de las compañías estables de ópera, ballet y conciertos.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6019,
            'longitude': -58.3831,
            'inauguration_year': 1908,
            'visible': True
        },
        # Elemento 4: Puente de la Mujer
        {
            'name': 'Puente de la Mujer',
            'short_description': 'Puente peatonal giratorio en Puerto Madero, diseñado por Santiago Calatrava.',
            'full_description': 'Diseñado por el arquitecto español Santiago Calatrava, representa a una pareja bailando tango.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6067,
            'longitude': -58.3619,
            'inauguration_year': 2001,
            'visible': True
        },
        # Elemento 5: Cementerio de la Recoleta
        {
            'name': 'Cementerio de la Recoleta',
            'short_description': 'Famoso por sus bóvedas y mausoleos de figuras históricas.',
            'full_description': 'Alberga las tumbas de figuras notables de Argentina, como Eva Perón. Un paseo arquitectónico por diferentes estilos.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.5866,
            'longitude': -58.3916,
            'inauguration_year': 1822,
            'visible': True
        },
        # Elemento 6: Cabildo de Buenos Aires
        {
            'name': 'Cabildo de Buenos Aires',
            'short_description': 'Edificio colonial e hito de la Revolución de Mayo de 1810.',
            'full_description': 'Fue sede de la administración colonial y el escenario de la Revolución de Mayo.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.608,
            'longitude': -58.3739,
            'inauguration_year': 1748,
            'visible': True
        },
        # Elemento 7: Catedral Metropolitana
        {
            'name': 'Catedral Metropolitana',
            'short_description': 'Iglesia madre de Argentina, donde se encuentran los restos del Gral. San Martín.',
            'full_description': 'Catedral principal, alberga el mausoleo del Libertador José de San Martín.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6071,
            'longitude': -58.3732,
            'inauguration_year': 1827,
            'visible': True
        },
        # Elemento 8: Museo Nacional de Bellas Artes (MNBA)
        {
            'name': 'MNBA',
            'short_description': 'Museo de arte con la colección pública más grande del país.',
            'full_description': 'Colección de arte argentino e internacional de gran valor, incluyendo obras de Goya, Monet y Van Gogh.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.5828,
            'longitude': -58.3905,
            'inauguration_year': 1895,
            'visible': True
        },
        # Elemento 9: Glaciar Perito Moreno
        {
            'name': 'Glaciar Perito Moreno',
            'short_description': 'Impresionante masa de hielo en la Patagonia, famoso por sus rupturas.',
            'full_description': 'Uno de los glaciares más accesibles del Parque Nacional Los Glaciares. Es una de las reservas de agua dulce más importantes.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'El Calafate',
            'province': 'Santa Cruz',
            'latitude': -50.4633,
            'longitude': -73.0456,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 10: Cataratas del Iguazú (Lado Arg.)
        {
            'name': 'Cataratas del Iguazú',
            'short_description': 'Conjunto de saltos de agua considerado una de las Siete Maravillas Naturales del Mundo.',
            'full_description': 'Sistema de 275 saltos de agua, incluyendo la imponente "Garganta del Diablo", dentro de un parque nacional subtropical.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Puerto Iguazú',
            'province': 'Misiones',
            'latitude': -25.6953,
            'longitude': -54.4366,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 11: Cerro de los Siete Colores
        {
            'name': 'Cerro de los Siete Colores',
            'short_description': 'Montaña con una paleta de colores asombrosa, vista desde Purmamarca.',
            'full_description': 'Formación geológica visible desde la localidad de Purmamarca, en la Quebrada de Humahuaca (Patrimonio de la Humanidad).',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Purmamarca',
            'province': 'Jujuy',
            'latitude': -23.7431,
            'longitude': -65.4975,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 12: Quebrada de Humahuaca
        {
            'name': 'Quebrada de Humahuaca',
            'short_description': 'Valles y montañas del Noroeste Argentino, Patrimonio de la Humanidad.',
            'full_description': 'Un vasto cañón con formaciones geológicas y pueblos con rica historia precolombina.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Humahuaca',
            'province': 'Jujuy',
            'latitude': -23.2045,
            'longitude': -65.3481,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 13: Talampaya y Valle de la Luna
        {
            'name': 'Parque Nacional Talampaya',
            'short_description': 'Cañón de paredones rojizos con restos fósiles y arte rupestre.',
            'full_description': 'Parque Nacional y Patrimonio de la Humanidad en La Rioja, famoso por sus formaciones de arenisca y restos paleontológicos.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Villa Unión',
            'province': 'La Rioja',
            'latitude': -29.8333,
            'longitude': -67.8333,
            'inauguration_year': 1975,
            'visible': True
        },
        # Elemento 14: Cerro Aconcagua
        {
            'name': 'Cerro Aconcagua',
            'short_description': 'La montaña más alta de América, en la Cordillera de los Andes.',
            'full_description': 'Ubicado en el Parque Provincial Aconcagua, es un desafío para montañistas de todo el mundo.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Las Heras',
            'province': 'Mendoza',
            'latitude': -32.6533,
            'longitude': -70.0116,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 15: Tren a las Nubes
        {
            'name': 'Tren a las Nubes',
            'short_description': 'Uno de los ferrocarriles más altos del mundo, en Salta.',
            'full_description': 'Recorrido turístico que asciende a 4200 metros sobre el nivel del mar a través de viaductos y zigzags.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Salta',
            'province': 'Salta',
            'latitude': -24.782,
            'longitude': -65.4116,
            'inauguration_year': 1972,
            'visible': True
        },
        # Elemento 16: Península Valdés
        {
            'name': 'Península Valdés',
            'short_description': 'Reserva natural en Chubut, santuario de fauna marina (ballenas, lobos, elefantes marinos).',
            'full_description': 'Patrimonio de la Humanidad, famosa por el avistaje de ballena franca austral.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Puerto Madryn',
            'province': 'Chubut',
            'latitude': -42.4,
            'longitude': -63.7,
            'inauguration_year': 1999,
            'visible': True
        },
        # Elemento 17: Cueva de las Manos
        {
            'name': 'Cueva de las Manos',
            'short_description': 'Sitio arqueológico con pinturas rupestres de 9.000 años de antigüedad.',
            'full_description': 'Patrimonio de la Humanidad. Pinturas de manos, guanacos y escenas de caza.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Perito Moreno',
            'province': 'Santa Cruz',
            'latitude': -47.1601,
            'longitude': -70.6657,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 18: Ushuaia - Fin del Mundo
        {
            'name': 'Ushuaia (Fin del Mundo)',
            'short_description': 'Ciudad más austral del mundo y puerta de entrada a la Antártida.',
            'full_description': 'Ubicada en Tierra del Fuego, rodeada de montañas y el Canal Beagle.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Ushuaia',
            'province': 'Tierra del Fuego',
            'latitude': -54.8019,
            'longitude': -68.3029,
            'inauguration_year': 1884,
            'visible': True
        },
        # Elemento 19: Manzana Jesuítica
        {
            'name': 'Manzana Jesuítica',
            'short_description': 'Bloque jesuítico en Córdoba, Patrimonio Mundial.',
            'full_description': 'Comprende la Capilla Doméstica, el Colegio Nacional de Monserrat y la Universidad Nacional de Córdoba (antigua Universidad Jesuítica).',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Córdoba',
            'province': 'Córdoba',
            'latitude': -31.4206,
            'longitude': -64.1878,
            'inauguration_year': 1622,
            'visible': True
        },
        # Elemento 20: Parque Nacional Los Alerces
        {
            'name': 'P.N. Los Alerces',
            'short_description': 'Área protegida en Chubut, famosa por sus bosques de alerces milenarios.',
            'full_description': 'Bosque de Alerces o Lahuan, una de las especies arbóreas más longevas del planeta.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Esquel',
            'province': 'Chubut',
            'latitude': -42.8167,
            'longitude': -71.7,
            'inauguration_year': 1937,
            'visible': True
        },
        # Elemento 21: Bariloche (Centro Cívico)
        {
            'name': 'Centro Cívico Bariloche',
            'short_description': 'Corazón arquitectónico y administrativo de la ciudad, de estilo alpino.',
            'full_description': 'Conjunto de edificios con arquitectura en piedra y madera, representativo de la Patagonia andina.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'San Carlos de Bariloche',
            'province': 'Río Negro',
            'latitude': -41.1337,
            'longitude': -71.3093,
            'inauguration_year': 1940,
            'visible': True
        },
        # Elemento 22: El Chaltén (Fitz Roy)
        {
            'name': 'Monte Fitz Roy',
            'short_description': 'Impresionante pico montañoso, ícono del trekking y la escalada en Patagonia.',
            'full_description': 'Ubicado en el Parque Nacional Los Glaciares, famoso por su silueta y los senderos de trekking.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'El Chaltén',
            'province': 'Santa Cruz',
            'latitude': -49.2786,
            'longitude': -73.0456,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 23: Templo Pucará de Tilcara
        {
            'name': 'Pucará de Tilcara',
            'short_description': 'Fortaleza prehispánica restaurada en la Quebrada de Humahuaca.',
            'full_description': 'Asentamiento indígena de hace más de 900 años, ofrece vistas panorámicas del valle.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Tilcara',
            'province': 'Jujuy',
            'latitude': -23.5855,
            'longitude': -65.4055,
            'inauguration_year': 1985,
            'visible': True
        },
        # Elemento 24: Faro de San Antonio
        {
            'name': 'Faro San Antonio',
            'short_description': 'Faro histórico en la Costa Atlántica, ubicado en el Cabo San Antonio.',
            'full_description': 'Conocido como el Faro de Punta Rasa, marca la entrada a la Bahía de Samborombón.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'San Clemente del Tuyú',
            'province': 'Buenos Aires',
            'latitude': -36.275,
            'longitude': -56.766,
            'inauguration_year': 1892,
            'visible': True
        },
        # Elemento 25: Museo Histórico Nacional
        {
            'name': 'Museo Histórico Nacional',
            'short_description': 'Museo dedicado a la historia argentina, en el Parque Lezama.',
            'full_description': 'Alberga colecciones relacionadas con la Revolución de Mayo, las Guerras de la Independencia y el siglo XIX argentino.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Buenos Aires',
            'province': 'Ciudad Autónoma de Buenos Aires',
            'latitude': -34.6288,
            'longitude': -58.3662,
            'inauguration_year': 1897,
            'visible': True
        },
        # Elemento 26: El Pucará (Patrimonio arqueológico)
        {
            'name': 'Pucará de La Paya',
            'short_description': 'Ruinas de una antigua fortaleza indígena en el Valle Calchaquí.',
            'full_description': 'Vestigios arqueológicos de una población precolombina, cerca de Cachi.',
            'category_id': 1,
            'conservation_state_id': 1,
            'city': 'Cachi',
            'province': 'Salta',
            'latitude': -25.2106,
            'longitude': -66.1643,
            'inauguration_year': 1985,
            'visible': True
        }
    ]

    for site_data in sites_data:
        try:
            site = sites_repository.create_site(
                name=site_data['name'],
                short_description=site_data['short_description'],
                full_description=site_data['full_description'],
                category_id=site_data['category_id'],
                conservation_state_id=site_data['conservation_state_id'],
                city=site_data.get('city'),
                province=site_data.get('province'),
                latitude=site_data.get('latitude'),
                longitude=site_data.get('longitude'),
                inauguration_year=site_data.get('inauguration_year'),
                registration_date=date.today(),
                visible=site_data.get('visible', False)
            )
            site_history_repository.create_site_history(
                    site_id=site.id,
                    change_type_id=1,
                    user_id=1
            )

            print(f"  ✅ Sitio creado: {site_data['name']}")
        except Exception as e:
            print(f"  ❌ Error creando sitio {site_data['name']}: {str(e)}")
    publicUser = user_repository.get_public_user_by_email("public@hotmail.com")
    if not publicUser:
        publicUser = user_repository.create_public_user(
            email="public@hotmail.com",
            name="Usuario Publico",
            picture=None,
        )
    review_repository.create_review(site_id=1, public_user_id=publicUser.id, rating=5, content="¡Un lugar impresionante y lleno de historia!")
    review_repository.create_review(site_id=2, public_user_id=publicUser.id, rating=4, content="El Obelisco es un ícono de Buenos Aires, ¡vale la pena visitarlo!",status="approved")
    review_repository.create_review(site_id=3, public_user_id=publicUser.id, rating=5, content="El Teatro Colón tiene una acústica increíble. ¡Una experiencia inolvidable!",status="rejected",rejection_reason="Contenido inapropiado")

    return sites_data


def run():
    print("🏛 Iniciando seeds de sitios históricos...")

    categories, categories_data = seed_category()
    conservation_states, conservation_states_data = seed_conservation_state()
    sites_data = seed_sites()

    print("🎉 Seeds de sitios completados exitosamente!")
    print(f"📊 Resumen:")
    print(f"  - Categorías creadas: {len(categories_data)}")
    print(f"  - Estados de conservación creados: {len(conservation_states_data)}")
    print(f"  - Sitios históricos creados: {len(sites_data)}")
