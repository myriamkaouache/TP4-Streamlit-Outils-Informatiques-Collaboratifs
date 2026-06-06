# *******************************************************
# Nom ......... : app.py
# Rôle ........ : Application Streamlit pour affichage d'images EXIF (TP4)
# Auteur ...... : Myriam KAOUACHE
# Version ..... : V0.1 du 15/06/2026
# Licence ..... : Réalisé dans le cadre du cours UE Outils informatiques collaboratifs (Exercice 4.2)
# Usage ....... : streamlit run app.py
# *******************************************************

# Import des bibliothèques
import streamlit as st
import folium
import piexif
import piexif.helper
from streamlit.components.v1 import html
from PIL import Image

# Titre application
st.title("Application Streamlit pour affichage d'images EXIF (TP4)")

# Chargement image 
img = Image.open("zendaya.jpg")
st.image(img, caption="Zendaya")

# Conversion vers format EXIF
def to_deg(value):
    d = int(value)
    m = int((value - d) * 60)
    s = int(((value - d) * 60 - m) * 60 * 100)
    return (d, 1), (m, 1), (s, 100)

# Lecture EXIF de l’image 
exif_bytes = img.info.get("exif")

# Création de la structure EXIF de l’image
# Ce dictionnaire permet de représenter et stocker les métadonnées EXIF.
# Il est utilisé même si l’image ne contient pas de données EXIF au départ.
if exif_bytes:
    exif_dict = piexif.load(exif_bytes)
else:
    exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}

# Saisie des coordonnées GPS par l’utilisateur via l’interface Streamlit
# L’utilisateur entre une latitude et une longitude qui seront utilisées
# pour modifier les métadonnées GPS de l’image (EXIF)
lat = st.number_input("Latitude", value=48.8566, format="%.6f")
lon = st.number_input("Longitude", value=2.3522, format="%.6f")

# Conversion EXIF GPS
lat_deg = to_deg(abs(lat))
lon_deg = to_deg(abs(lon))

# Injection GPS EXIF
exif_dict["GPS"] = {
    piexif.GPSIFD.GPSLatitude: lat_deg,
    piexif.GPSIFD.GPSLatitudeRef: b"N" if lat >= 0 else b"S",
    piexif.GPSIFD.GPSLongitude: lon_deg,
    piexif.GPSIFD.GPSLongitudeRef: b"E" if lon >= 0 else b"W",
}

# Sauvegarde image
img.save("zendaya_gps.jpg", exif=piexif.dump(exif_dict))
st.success("GPS EXIF modifié avec succès")

# Formulaire Exif
st.header("Modification des métadonnées EXIF")

# Champs EXIF
auteur = st.text_input("Auteur de la photographie")
description = st.text_area("Description de la photographie")
appareil = st.text_input("Appareil photo utilisé")
titre = st.text_input("Titre de la photographie")
date_photo = st.date_input("Date de prise de vue")
ville = st.text_input("Ville")
pays = st.text_input("Pays")
copyright_txt = st.text_input("Copyright")
commentaire = st.text_area("Commentaire")

# Mise à jour EXIF
if st.button("Valider les métadonnées"):

    exif_dict["0th"][piexif.ImageIFD.Artist] = auteur.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.ImageDescription] = description.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.Copyright] = copyright_txt.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.Model] = appareil.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.Software] = titre.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.DateTime] = date_photo.strftime("%Y:%m:%d %H:%M:%S").encode("utf-8")

    exif_dict["0th"][piexif.ImageIFD.HostComputer] = ville.encode("utf-8")
    exif_dict["0th"][piexif.ImageIFD.Make] = pays.encode("utf-8")

    exif_dict["Exif"][piexif.ExifIFD.UserComment] = piexif.helper.UserComment.dump(commentaire)

    img.save("zendaya_gps.jpg", exif=piexif.dump(exif_dict))
    st.success("Métadonnées EXIF enregistrées")

# LECTURE GPS
img_gps = Image.open("zendaya_gps.jpg")
exif_data = img_gps.getexif()

st.subheader("Métadonnées EXIF présentes")

gps_info = exif_data.get_ifd(0x8825)

if gps_info:
    st.success("GPS détecté")

# Conversion GPS
def convert_to_degrees(value):
    d = value[0][0] / value[0][1]
    m = value[1][0] / value[1][1]
    s = value[2][0] / value[2][1]
    return d + m/60 + s/3600

lat_carte = lat
lon_carte = lon

# Extraction GPS EXIF
if gps_info:
    try:
        lat_carte = convert_to_degrees(gps_info[2])
        lon_carte =  convert_to_degrees(gps_info[4])

        if gps_info.get(1) in [b"S", "S"]:
            lat_carte = -lat_carte

        if gps_info.get(3) in [b"W", "W"]:
            lon_carte = -lon_carte
    except:
        pass

# Affichage coordonnées
st.write("Latitude EXIF :", lat_carte)
st.write("Longitude EXIF :", lon_carte)

# Carte GPS
m = folium.Map(location=[lat_carte, lon_carte], zoom_start=12)
folium.Marker([lat_carte, lon_carte]).add_to(m)
html(m._repr_html_(), height=400)

# CARTE DES DESTINATIONS
st.header("Carte des destinations à visiter")

lieux = {
    "Paris (habitation)": [48.8566, 2.3522],
    "Los Angeles": [34.0522, -118.2437],
    "Turquie": [39.9334, 32.8597],
    "Grèce": [37.9838, 23.7275],
    "Japon": [35.6762, 139.6503],
    "Islande": [64.1466, -21.9426],
    "Brésil": [-14.2350, -51.9253]
}

# Carte monde
map_ = folium.Map(location=[48.8566, 2.3522], zoom_start=2)

coords = []
for nom, coord in lieux.items():
    folium.Marker(coord, tooltip=nom).add_to(map_)
    coords.append(coord)

# Ligne entre POI en vert
folium.PolyLine(coords, color="green").add_to(map_)

html(map_._repr_html_(), height=500)