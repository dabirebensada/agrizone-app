import streamlit as st
import pandas as pd

# 1. CONFIGURATION DE LA PAGE
st.set_page_config(
    page_title="Smart Recommender",
    page_icon="🔴",
    layout="wide"
)

# Style Custom "Cyber-Red"
st.markdown("""
    <style>
    .main { background-color: #0a0505; color: white; }
    .stButton>button { background-color: #ff0033; color: white; border-radius: 10px; width: 100%; }
    .stSelectbox label, .stMultiSelect label { color: #ff0033 !important; font-weight: bold; }
    h1, h2, h3 { color: #ff0033; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { background-color: #1a1a1a; border-radius: 5px; color: white; padding: 10px; }
    .stTabs [aria-selected="true"] { background-color: #ff0033 !important; }
    </style>
    """, unsafe_allow_html=True)

# 2. CHARGEMENT DES DONNÉES
@st.cache_data
def load_data():
    # Chargement de la base agrizone_merge.csv 
    df = pd.read_csv('agrizone_merge.csv')
    return df

AM = load_data()

# 3. LOGIQUE INTERNE (Basée sur ton API originale) 
def produits_plus_vendus_meme_categorie(df, produit_row, n=10):
    # Filtrage par famille de produit 
    categorie_produit = df[df['famille2'] == produit_row['famille2']]
    produits_vendus = categorie_produit.groupby(['libelle', 'prix_vente_ht', 'code_produit'])['quantite'].sum().reset_index()
    produits_vendus = produits_vendus.sort_values(by='quantite', ascending=False).head(n)
    return produits_vendus

def obtenir_historique_commandes_client(df, id_client):
    return df[df['id_client'] == id_client]

# 4. SIDEBAR - SÉLECTION PRODUIT
st.sidebar.title("🔍 Catalogue")
# Utilisation du libelle uniquement pour l'affichage
nom_produit_ref = st.sidebar.selectbox(
    "Produit de référence :",
    options=sorted(AM['libelle'].unique())
)
# Extraction de la ligne correspondante pour la logique interne
produit_selectionne = AM[AM['libelle'] == nom_produit_ref].iloc[0]

st.title("🔴 Smart Recommender")
st.markdown("---")

# 5. INTERFACE PAR ONGLETS
tab1, tab2, tab3, tab4 = st.tabs(["🎯 Simple", "📦 Multi-Panier", "👤 Profil Client", "📖 Documentation"])

with tab1:
    st.subheader("Suggestions pour cet article")
    st.write(f"Parce que vous avez consulté : **{nom_produit_ref}**")
    
    recs = produits_plus_vendus_meme_categorie(AM, produit_selectionne)
    
    if not recs.empty:
        cols = st.columns(2)
        for i, (_, row) in enumerate(recs.iterrows()):
            with cols[i % 2]:
                # Affichage uniquement du nom et du prix
                st.info(f"**{row['libelle']}**\n\nPrix : {row['prix_vente_ht']}€")
    else:
        st.error("Aucune recommandation disponible.")

with tab2:
    st.subheader("Analyse de Panier")
    panier_noms = st.multiselect(
        "Simulez un panier d'achat :",
        options=sorted(AM['libelle'].unique()),
        default=[nom_produit_ref]
    )
    
    if st.button("Analyser le Cross-Selling"):
        for name in panier_noms:
            p_row = AM[AM['libelle'] == name].iloc[0]
            st.markdown(f"🔹 **Recommandations pour {name} :**")
            res = produits_plus_vendus_meme_categorie(AM, p_row, n=3)
            # Table sans le code produit
            st.table(res[['libelle', 'prix_vente_ht']].rename(columns={'libelle': 'Produit suggéré', 'prix_vente_ht': 'Prix (HT)'}))

with tab3:
    st.subheader("Espace Client")
    # Liste des IDs existants pour éviter les erreurs de saisie 
    ids_existants = sorted(AM['id_client'].dropna().unique().tolist())
    client_id = st.selectbox("Sélectionner un compte client pour test :", options=ids_existants)
    
    historique = obtenir_historique_commandes_client(AM, client_id)
    st.success(f"Client reconnu : {len(historique)} commande(s) dans l'historique.")
    
    st.markdown("### Votre sélection personnalisée")
    # Logique basée sur le dernier achat 
    dernier_achat = historique.iloc[-1]
    rec_perso = produits_plus_vendus_meme_categorie(AM, dernier_achat, n=5)
    st.table(rec_perso[['libelle', 'prix_vente_ht']].rename(columns={'libelle': 'Suggestion pour vous', 'prix_vente_ht': 'Prix'}))

with tab4:
    st.subheader("📖 Notes de Développement")
    st.markdown("""
    ### 📊 À propos des données
    Le projet repose sur une base confidentielles de données fusionnée regroupant :
    * **Commandes** : Historique complet avec quantités et dates.
    * **Produits** : Classification hiérarchisée en 3 niveaux (Familles).
    * **Clients** : Profils segmentés entre nouveaux et anciens clients.
    * **Feedback** : Avis textuels et notes de satisfaction.

    ### ⚙️ Architecture de l'API
    L'algorithme implémente une logique de recommandation par filtrage collaboratif simple :
    1. **Niveau 1 (Simple)** : Analyse la catégorie d'un produit et identifie les articles ayant le plus gros volume de ventes historiques.
    2. **Niveau 2 (Multi)** : Applique cette logique à un ensemble d'articles pour maximiser les opportunités de vente croisée (*cross-selling*).
    3. **Niveau 3 (Avancé)** : Personnalise le flux. Si le client est identifié, le système priorise les familles de produits qu'il a déjà consommées pour proposer des articles complémentaires.
    """)

# 6. FOOTER
st.markdown("---")
st.caption("Conçu par DABIRÉ BEN SADA CHRIS | Data & Computer Science")