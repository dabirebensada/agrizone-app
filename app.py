import streamlit as st
import pandas as pd

# 1. CONFIGURATION DE LA PAGE
st.set_page_config(
    page_title="Recommender System",
    page_icon="📊",
    layout="wide"
)

# Style Custom pour coller à ton thème Rouge & Noir
st.markdown("""
    <style>
    .main { background-color: #0a0505; color: white; }
    .stButton>button { background-color: #ff0033; color: white; border-radius: 10px; }
    .stSelectbox label { color: #ff0033 !important; font-weight: bold; }
    h1, h2, h3 { color: #ff0033; }
    </style>
    """, unsafe_allow_html=True)

# 2. CHARGEMENT DES DONNÉES (Caché pour la performance)
@st.cache_data
def load_data():
    df = pd.read_csv('agrizone_merge.csv')
    # Nettoyage rapide pour le selectbox
    df['display_name'] = df['libelle'] + " (" + df['code_produit'] + ")"
    return df

AM = load_data()

# 3. FONCTIONS DE RECOMMANDATION (Tes fonctions originales)
def produits_plus_vendus_meme_categorie(df, produit_row, n=10):
    categorie_produit = df[df['famille2'] == produit_row['famille2']]
    produits_vendus = categorie_produit.groupby(['code_produit', 'libelle', 'prix_vente_ht'])['quantite'].sum().reset_index()
    produits_vendus = produits_vendus.sort_values(by='quantite', ascending=False).head(n)
    return produits_vendus

def obtenir_historique_commandes_client(df, id_client):
    return df[df['id_client'] == id_client]

# 4. INTERFACE UTILISATEUR (SIDEBAR)
st.sidebar.title("🔍 Configuration")
st.sidebar.markdown("Sélectionnez un produit pour simuler une recommandation.")

# Au lieu de taper le code, on cherche par nom de produit (plus pro)
target_product_name = st.sidebar.selectbox(
    "Choisir un produit :",
    options=AM['display_name'].unique()
)

# Récupérer la ligne du produit sélectionné
produit_selectionne = AM[AM['display_name'] == target_product_name].iloc[0]

st.title("🔴 Agrizone Smart Recommender")
st.markdown("---")

# 5. AFFICHAGE PAR ONGLETS (Équivalent de tes 3 endpoints)
tab1, tab2, tab3 = st.tabs(["🎯 Recommandation Simple", "📦 Recommandation Multi", "👤 Profil Client"])

with tab1:
    st.subheader("Top 10 des produits similaires")
    st.write(f"Basé sur : **{produit_selectionne['libelle']}**")
    
    recommandations = produits_plus_vendus_meme_categorie(AM, produit_selectionne)
    
    if not recommandations.empty:
        # Affichage propre sous forme de colonnes
        cols = st.columns(2)
        for i, row in recommandations.iterrows():
            with cols[i % 2]:
                st.info(f"**{row['libelle']}**\n\nCode: {row['code_produit']} | Prix: {row['prix_vente_ht']}€")
    else:
        st.error("Aucune recommandation trouvée.")

with tab2:
    st.subheader("Analyse de panier multiple")
    selected_codes = st.multiselect(
        "Sélectionnez plusieurs produits pour votre panier :",
        options=AM['display_name'].unique(),
        default=[target_product_name]
    )
    
    if st.button("Générer Recommandations Panier"):
        for name in selected_codes:
            row_prod = AM[AM['display_name'] == name].iloc[0]
            st.markdown(f"**Pour {row_prod['libelle']} :**")
            res = produits_plus_vendus_meme_categorie(AM, row_prod, n=3)
            st.dataframe(res[['libelle', 'code_produit', 'prix_vente_ht']], use_container_width=True)

with tab3:
    st.subheader("Recommandation Personnalisée")
    id_client_input = st.text_input("Saisir un ID Client (ex: 146750.0) :", value="146750.0")
    
    if id_client_input:
        historique = obtenir_historique_commandes_client(AM, float(id_client_input))
        
        if not historique.empty:
            st.success(f"Client régulier identifié. Historique : {len(historique)} commandes.")
            st.markdown("### Suggestions basées sur le profil :")
            # Logique simplifiée pour l'exemple
            last_prod = historique.iloc[-1]
            rec_custom = produits_plus_vendus_meme_categorie(AM, last_prod, n=5)
            st.table(rec_custom[['libelle', 'prix_vente_ht']])
        else:
            st.warning("Nouveau client détecté. Affichage des meilleures ventes générales.")
            st.table(AM.groupby('libelle')['quantite'].sum().sort_values(ascending=False).head(5))

# 6. FOOTER
st.markdown("---")
st.caption("Projet - DABIRÉ BEN SADA CHRIS | Angers")