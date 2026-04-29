import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

st.set_page_config(page_title="Gestion Scolaire", layout="wide")
st.title("🏫 Gestion des notes - École privée")

# Initialisation des fichiers CSV
def init_files():
    if not os.path.exists("eleves.csv"):
        pd.DataFrame(columns=["ID", "Nom", "Prénom", "Classe"]).to_csv("eleves.csv", index=False)
    if not os.path.exists("notes.csv"):
        pd.DataFrame(columns=["Élève", "Matière", "Note", "Coefficient"]).to_csv("notes.csv", index=False)
    if not os.path.exists("matieres.csv"):
        pd.DataFrame(columns=["Matière", "Coefficient"]).to_csv("matieres.csv", index=False)

init_files()

# Menu latéral
menu = st.sidebar.selectbox("Menu", ["👥 Élèves", "📝 Notes", "📊 Moyennes", "📄 Bulletins"])

# ==================== GESTION DES ÉLÈVES ====================
if menu == "👥 Élèves":
    st.subheader("👥 Gestion des élèves")
    
    df_eleves = pd.read_csv("eleves.csv")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### 📋 Liste des élèves")
        if not df_eleves.empty:
            st.dataframe(df_eleves, use_container_width=True)
        else:
            st.info("Aucun élève pour le moment")
    
    with col2:
        st.write("### ➕ Ajouter un élève")
        with st.form("ajout_eleve"):
            nom = st.text_input("Nom")
            prenom = st.text_input("Prénom")
            classe = st.selectbox("Classe", ["6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale"])
            if st.form_submit_button("Ajouter"):
                if nom and prenom:
                    new_id = len(df_eleves) + 1 if not df_eleves.empty else 1
                    new_eleve = pd.DataFrame([[new_id, nom, prenom, classe]], 
                                              columns=["ID", "Nom", "Prénom", "Classe"])
                    df_eleves = pd.concat([df_eleves, new_eleve], ignore_index=True)
                    df_eleves.to_csv("eleves.csv", index=False)
                    st.success(f"✅ {prenom} {nom} ajouté !")
                    st.rerun()
    
    # Suppression / modification
    if not df_eleves.empty:
        st.write("### ✏️ Modifier ou supprimer")
        df_eleves["Nom complet"] = df_eleves["Prénom"] + " " + df_eleves["Nom"]
        eleve_choisi = st.selectbox("Choisir un élève", df_eleves["Nom complet"])
        
        col_del, col_mod = st.columns(2)
        
        with col_del:
            if st.button("🗑️ Supprimer", use_container_width=True):
                index = df_eleves[df_eleves["Nom complet"] == eleve_choisi].index
                df_eleves.drop(index, inplace=True)
                df_eleves.drop(columns=["Nom complet"], inplace=True)
                df_eleves.to_csv("eleves.csv", index=False)
                st.success("Élève supprimé")
                st.rerun()
        
        with col_mod:
            if st.button("📝 Modifier la classe", use_container_width=True):
                nouvelle_classe = st.selectbox("Nouvelle classe", ["6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale"])
                if nouvelle_classe:
                    idx = df_eleves[df_eleves["Nom complet"] == eleve_choisi].index[0]
                    df_eleves.loc[idx, "Classe"] = nouvelle_classe
                    df_eleves.drop(columns=["Nom complet"], inplace=True)
                    df_eleves.to_csv("eleves.csv", index=False)
                    st.success("Classe modifiée")
                    st.rerun()

# ==================== SAISIE DES NOTES ====================
elif menu == "📝 Notes":
    st.subheader("📝 Saisie des notes")
    
    df_eleves = pd.read_csv("eleves.csv")
    df_notes = pd.read_csv("notes.csv")
    
    if df_eleves.empty:
        st.warning("⚠️ Ajoutez d'abord des élèves dans l'onglet 'Élèves'")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### ✏️ Nouvelle note")
            with st.form("ajout_note"):
                eleve = st.selectbox("Élève", df_eleves["Prénom"] + " " + df_eleves["Nom"])
                matiere = st.text_input("Matière", "Maths")
                note = st.number_input("Note (0-20)", 0.0, 20.0, step=0.5)
                coefficient = st.number_input("Coefficient", 1, 5, value=1)
                
                if st.form_submit_button("Enregistrer"):
                    new_note = pd.DataFrame([[eleve, matiere, note, coefficient]], 
                                             columns=["Élève", "Matière", "Note", "Coefficient"])
                    df_notes = pd.concat([df_notes, new_note], ignore_index=True)
                    df_notes.to_csv("notes.csv", index=False)
                    st.success("Note enregistrée !")
        
        with col2:
            st.write("### 📋 Dernières notes")
            if not df_notes.empty:
                st.dataframe(df_notes.tail(10), use_container_width=True)
            else:
                st.info("Aucune note saisie")

# ==================== MOYENNES ====================
elif menu == "📊 Moyennes":
    st.subheader("📊 Relevé des moyennes")
    
    df_eleves = pd.read_csv("eleves.csv")
    df_notes = pd.read_csv("notes.csv")
    
    if df_eleves.empty or df_notes.empty:
        st.warning("⚠️ Pas assez de données. Ajoutez des élèves et des notes.")
    else:
        # Calcul des moyennes
        moyennes = []
        for _, eleve in df_eleves.iterrows():
            nom_complet = f"{eleve['Prénom']} {eleve['Nom']}"
            notes_eleve = df_notes[df_notes["Élève"] == nom_complet]
            
            if not notes_eleve.empty:
                total_pondere = (notes_eleve["Note"] * notes_eleve["Coefficient"]).sum()
                total_coeff = notes_eleve["Coefficient"].sum()
                moyenne = total_pondere / total_coeff if total_coeff > 0 else 0
            else:
                moyenne = 0
            
            moyennes.append({
                "Élève": nom_complet,
                "Classe": eleve["Classe"],
                "Moyenne": round(moyenne, 2)
            })
        
        df_moyennes = pd.DataFrame(moyennes)
        df_moyennes = df_moyennes.sort_values("Moyenne", ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### 🏆 Classement général")
            st.dataframe(df_moyennes, use_container_width=True)
        
        with col2:
            st.write("### 📊 Graphique")
            st.bar_chart(df_moyennes.set_index("Élève")["Moyenne"])
        
        # Filtre par classe
        st.write("### 🔍 Filtre par classe")
        classe_filtre = st.selectbox("Classe", ["Toutes"] + list(df_moyennes["Classe"].unique()))
        if classe_filtre != "Toutes":
            df_filtre = df_moyennes[df_moyennes["Classe"] == classe_filtre]
            st.dataframe(df_filtre, use_container_width=True)

# ==================== BULLETINS PDF ====================
elif menu == "📄 Bulletins":
    st.subheader("📄 Générer un bulletin PDF")
    
    df_eleves = pd.read_csv("eleves.csv")
    df_notes = pd.read_csv("notes.csv")
    
    if df_eleves.empty:
        st.warning("⚠️ Aucun élève")
    else:
        eleve = st.selectbox("Choisir un élève", df_eleves["Prénom"] + " " + df_eleves["Nom"])
        nom_complet = eleve
        
        notes_eleve = df_notes[df_notes["Élève"] == nom_complet]
        
        if notes_eleve.empty:
            st.warning("Aucune note pour cet élève")
        else:
            # Regrouper par matière
            matieres = notes_eleve.groupby("Matière")["Note"].mean().to_dict()
            
            if st.button("📑 Générer le bulletin PDF"):
                # Création du PDF
                c = canvas.Canvas(f"bulletin_{nom_complet.replace(' ', '_')}.pdf", pagesize=letter)
                c.setFont("Helvetica-Bold", 16)
                c.drawString(100, 750, f"BULLETIN SCOLAIRE")
                c.setFont("Helvetica", 12)
                c.drawString(100, 720, f"Élève : {nom_complet}")
                c.drawString(100, 700, f"Date : {pd.Timestamp.now().strftime('%d/%m/%Y')}")
                
                y = 660
                c.setFont("Helvetica-Bold", 12)
                c.drawString(100, y, "Matière")
                c.drawString(300, y, "Moyenne /20")
                
                y -= 30
                c.setFont("Helvetica", 12)
                for matiere, note in matieres.items():
                    c.drawString(100, y, matiere)
                    c.drawString(300, y, f"{note:.2f}")
                    y -= 25
                
                # Moyenne générale
                moyenne_generale = sum(matieres.values()) / len(matieres) if matieres else 0
                y -= 20
                c.setFont("Helvetica-Bold", 12)
                c.drawString(100, y, "Moyenne générale :")
                c.drawString(300, y, f"{moyenne_generale:.2f}/20")
                
                c.save()
                st.success(f"Bulletin généré !")
                
                # Proposer le téléchargement
                with open(f"bulletin_{nom_complet.replace(' ', '_')}.pdf", "rb") as f:
                    st.download_button("📥 Télécharger le PDF", f, file_name=f"bulletin_{nom_complet}.pdf")