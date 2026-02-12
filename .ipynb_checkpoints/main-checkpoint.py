from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd


AM = pd.read_csv('agrizone_merge.csv')

# Les fonctions de recommandation
def produits_plus_vendus_meme_categorie(AM, produit, n=10):
    categorie_produit = AM[AM['famille2'] == produit['famille2']]
    produits_vendus = categorie_produit.groupby('code_produit')['quantite'].sum().reset_index()
    produits_vendus = produits_vendus.sort_values(by='quantite', ascending=False).head(n)
    return produits_vendus

def obtenir_historique_commandes_client(id_client):
    # CORRECTION ICI AUSSI : Chemin relatif
    historique_commandes = pd.read_csv('agrizone_merge.csv')
    historique_commandes_client = historique_commandes[historique_commandes['id_client'] == id_client]
    return historique_commandes_client

def obtenir_produits_achetes(historique_commandes_client):
    produits_achetes = historique_commandes_client['code_produit'].unique()
    return produits_achetes

def recommander_aux_clients_reguliers(AM, codes_produits, produits_achetes):
    produits_recommandes = {}
    for code_produit in codes_produits:
        produit_demande = AM[AM['code_produit'] == code_produit].iloc[0]
        produits_recommandes[code_produit] = produits_plus_vendus_meme_categorie(AM, produit_demande).to_dict(orient='records')
    return produits_recommandes

def recommander_aux_nouveaux_clients(AM, codes_produits):
    produits_recommandes = {}
    for code_produit in codes_produits:
        produit_demande = AM[AM['code_produit'] == code_produit].iloc[0]
        produits_recommandes[code_produit] = produits_plus_vendus_meme_categorie(AM, produit_demande).to_dict(orient='records')
    return produits_recommandes


description = """
# Description de l'API :
Ceci est un template FastAPI de DABIRÉ BEN SADA CHRIS, contenant 3 endpoints. Un premier qui recommande les 10 meilleurs produits de la même famille un seul produit donné en fonction de son code produit. Un deuxieme qui recommande pour 5 produits, les 10 meilleurs produits de la même famille pour chacun des produit donné en fonction de leur code produit. Un troisième qui recommande un ou plusieurs produits en fonction d'un id_client et qui prend en compte le fait que le client soit nouveau ou pas pour renvoyer une liste de produits recommandés en fonction du nombre de produits saisis. Le troisième endpoint est une sorte de recommandation personalisée en fonction du type de client. 
"""


tags_metadata = [
    {
        "name": "Recommandation",
        "description": "Endpoints de recommandation",
    }   
]



# Les modèles Pydantic pour les données d'entrée
class CodeProduit(BaseModel):
    code_produit: str
    
class CodesProduits(BaseModel):
    codes_produits: list[str]

class RequeteRecommandationAvancee(BaseModel):
    codes_produits: list[str]
    id_client: str


app = FastAPI(
    title="Ben-fastapi",
    version="1.0.0",
    description=description,
    openapi_tags=tags_metadata
)

@app.get("/", tags=["General"])
async def root():
    return {"message": "L'API de Ben fonctionne ! Allez sur /docs pour tester."}


# Endpoint pour la recommandation par code produit ( recommandation simple ) 
@app.post("/recommandation/code_produit/", tags=["Recommandation"])
async def recommandation_par_code_produit(code_produit: CodeProduit):
    produit_demande = code_produit.code_produit
    produit_demande = AM[AM['code_produit'] == produit_demande].iloc[0]
    produits_recommandes = produits_plus_vendus_meme_categorie(AM, produit_demande)
    if produits_recommandes.empty:
        raise HTTPException(status_code=404, detail="Aucun produit recommandé trouvé pour le code produit donné")
    return {"liste des produits recommandés": produits_recommandes.to_dict(orient='records')}

# Endpoint pour la recommandation multiple
@app.post("/recommandation/multi/", tags=["Recommandation"])
async def recommandation_multi_endpoint(codes_produits: CodesProduits):
    # CORRECTION ICI : Utilisation de la fonction existante qui gère déjà une liste
    produits_recommandes = recommander_aux_nouveaux_clients(AM, codes_produits.codes_produits)
    return {"produits_recommandes": produits_recommandes}

# Endpoint pour la recommandation avancée
@app.post("/recommandation/avancee/", tags=["Recommandation"])
async def recommandation_avancee_endpoint(requete: RequeteRecommandationAvancee):
    produits_achetes = obtenir_produits_achetes(obtenir_historique_commandes_client(requete.id_client))
    if produits_achetes:
        produits_recommandes = recommander_aux_clients_reguliers(AM, requete.codes_produits, produits_achetes)
        client_nouveau = False
    else:
        produits_recommandes = recommander_aux_nouveaux_clients(AM, requete.codes_produits)
        client_nouveau = True
    return {"client_nouveau": client_nouveau, "produits_recommandes": produits_recommandes}