import streamlit as st
import pandas as pd
from datetime import datetime
import random

# Configuration de la page
st.set_page_config(page_title="Espace Famille - Aplim", page_icon="🏫", layout="wide")

# ==================== CSS POUR LE STYLE ====================
st.markdown("""
<style>
    /* Style général */
    .stApp {
        background-color: #f5f7fb;
    }
    
    /* En-tête */
    .header {
        background: linear-gradient(135deg, #2c3e66 0%, #1a2a4a 100%);
        padding: 1.5rem 2rem;
        border-radius: 0 0 20px 20px;
        color: white;
        margin-bottom: 2rem;
    }
    
    .header h1 {
        margin: 0;
        font-size: 1.5rem;
    }
    
    .header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 0.9rem;
    }
    
    /* Cartes */
    .card {
        background: white;
        border-radius: 15px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid #e0e5ec;
    }
    
    .card h3 {
        margin: 0 0 0.5rem 0;
        color: #2c3e66;
    }
    
    /* Badges de notification */
    .notification-badge {
        background-color: #e74c3c;
        color: white;
        border-radius: 50%;
        padding: 2px 8px;
        font-size: 0.7rem;
        font-weight: bold;
        margin-left: 8px;
        display: inline-block;
    }
    
    /* Menu personnalisé */
    .menu-item {
        padding: 10px 15px;
        margin: 5px 0;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.2s;
        color: #2c3e66;
    }
    
    .menu-item:hover {
        background-color: #e8f0fe;
    }
    
    .menu-item-active {
        background-color: #2c3e66;
        color: white;
    }
    
    /* Enfant card */
    .enfant-card {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #2c3e66;
        cursor: pointer;
        transition: all 0.2s;
    }
    
    .enfant-card:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    /* Message non lu */
    .message-unread {
        background-color: #fff3e0;
        border-left: 3px solid #f39c12;
    }
    
    /* Bouton déconnexion */
    .logout-btn {
        margin-top: 2rem;
        padding: 0.5rem;
        text-align: center;
        border-top: 1px solid #e0e5ec;
        color: #e74c3c;
    }
</style>
""", unsafe_allow_html=True)

# ==================== DONNÉES SIMULÉES ====================
# Parent connecté
parent = {
    "nom": "M. James POTTER",
    "ecole": "Ensemble Scolaire APLIM",
    "enfants": [
        {"prenom": "Harry", "nom": "POTTER", "classe": "3ème", "id": 1, "notifications": 6},
        {"prenom": "Nathan", "nom": "POTTER", "classe": "6ème", "id": 2, "notifications": 0},
        {"prenom": "Tiphaine", "nom": "POTTER", "classe": "CM2", "id": 3, "notifications": 2}
    ]
}

# Messages
messages = [
    {"expediteur": "Mme Dubois (Prof Maths)", "objet": "Réunion parents-profs", "date": "2024-03-15", "lu": False, "contenu": "La réunion aura lieu le 22 mars à 18h."},
    {"expediteur": "Secrétariat", "objet": "Facture mensuelle", "date": "2024-03-10", "lu": True, "contenu": "Votre facture de mars est disponible."},
    {"expediteur": "M. Martin (CPE)", "objet": "Sortie scolaire", "date": "2024-03-12", "lu": False, "contenu": "La sortie au musée est confirmée pour le 5 avril."},
    {"expediteur": "Vie scolaire", "objet": "Absence de Harry", "date": "2024-03-14", "lu": False, "contenu": "Harry était absent hier, merci de fournir un justificatif."},
]

# Documents
documents = [
    {"nom": "Règlement intérieur", "date": "2024-01-10", "type": "PDF"},
    {"nom": "Calendrier 2024-2025", "date": "2024-02-01", "type": "PDF"},
    {"nom": "Brochure activités", "date": "2024-03-01", "type": "PDF"},
]

# Notes des enfants
notes_enfants = {
    1: {"Harry": [{"matiere": "Maths", "note": 16, "moyenne_classe": 13},
                  {"matiere": "Français", "note": 14, "moyenne_classe": 12.5},
                  {"matiere": "Anglais", "note": 18, "moyenne_classe": 14}]},
    2: {"Nathan": [{"matiere": "Maths", "note": 12, "moyenne_classe": 11},
                   {"matiere": "Français", "note": 15, "moyenne_classe": 12}]},
    3: {"Tiphaine": [{"matiere": "Maths", "note": 17, "moyenne_classe": 14},
                     {"matiere": "Français", "note": 16, "moyenne_classe": 13},
                     {"matiere": "Sciences", "note": 15, "moyenne_classe": 13.5}]}
}

# Situations financières
situation_financiere = {
    "total_scolarite": 2450.00,
    "paye": 1800.00,
    "reste": 650.00,
    "echeances": [
        {"date": "15/04/2024", "montant": 325.00, "statut": "À venir"},
        {"date": "15/05/2024", "montant": 325.00, "statut": "À venir"}
    ],
    "dernier_paiement": {"date": "15/02/2024", "montant": 325.00, "statut": "Payé"}
}

# ==================== SIDEBAR (MENU LATÉRAL) ====================
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <div style="background: #2c3e66; width: 60px; height: 60px; border-radius: 50%; margin: 0 auto 1rem; display: flex; align-items: center; justify-content: center;">
            <span style="font-size: 2rem;">🏫</span>
        </div>
        <h3 style="color: #2c3e66;">Mon espace Famille</h3>
        <p style="color: #666; font-size: 0.9rem;">M. James POTTER</p>
        <hr>
    </div>
    """, unsafe_allow_html=True)
    
    # Menu items avec badges de notification
    menu_items = {
        "🏠 Accueil": 0,
        "👤 Vos informations": 0,
        "💰 Situation financière": 0,
        "💳 Paiements en ligne": 0,
        "💬 Messagerie": len([m for m in messages if not m["lu"]]),
        "📄 Documents": 0,
        "📁 Espaces de travail": 0,
        "📜 Attestation d'assurance scolaire": 0
    }
    
    # Stocker la sélection du menu
    if "menu_selection" not in st.session_state:
        st.session_state.menu_selection = "🏠 Accueil"
    if "enfant_selected" not in st.session_state:
        st.session_state.enfant_selected = None
    
    for item, notif_count in menu_items.items():
        col1, col2 = st.columns([0.85, 0.15])
        with col1:
            if st.button(item, key=item, use_container_width=True):
                st.session_state.menu_selection = item
                # Reset enfant sélectionné quand on change de menu
                if item != "🏠 Accueil":
                    st.session_state.enfant_selected = None
        with col2:
            if notif_count > 0:
                st.markdown(f'<span class="notification-badge">{notif_count}</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Liste des enfants avec badges
    st.markdown("### 👨‍👩‍👧‍👦 Vos enfants")
    for enfant in parent["enfants"]:
        col1, col2 = st.columns([0.85, 0.15])
        with col1:
            if st.button(f"{enfant['prenom']} {enfant['nom']}", key=f"enfant_{enfant['id']}", use_container_width=True):
                st.session_state.enfant_selected = enfant
                st.session_state.menu_selection = "🏠 Accueil"
        with col2:
            if enfant["notifications"] > 0:
                st.markdown(f'<span class="notification-badge">{enfant["notifications"]}</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Contacter l'établissement
    if st.button("📞 Contacter l'établissement", use_container_width=True):
        st.session_state.menu_selection = "📞 Contacter l'établissement"
    
    # Déconnexion
    st.markdown("""
    <div class="logout-btn">
        🔓 Déconnexion
    </div>
    """, unsafe_allow_html=True)

# ==================== CONTENU PRINCIPAL ====================

# En-tête
st.markdown(f"""
<div class="header">
    <h1>📚 {parent['ecole']}</h1>
    <p>Bienvenue {parent['nom']}</p>
</div>
""", unsafe_allow_html=True)

# ==================== PAGE ACCUEIL ====================
if st.session_state.menu_selection == "🏠 Accueil":
    st.markdown("### 🎓 Suivi de vos enfants")
    
    # Si un enfant est sélectionné, afficher ses détails
    if st.session_state.enfant_selected:
        enfant = st.session_state.enfant_selected
        st.markdown(f"## {enfant['prenom']} {enfant['nom']} - {enfant['classe']}")
        
        # Afficher les notes
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 📊 Dernières notes")
            notes = notes_enfants[enfant["id"]][enfant["prenom"]]
            
            for note in notes:
                col_note1, col_note2, col_note3 = st.columns([2, 1, 2])
                with col_note1:
                    st.write(f"**{note['matiere']}**")
                with col_note2:
                    if note['note'] >= 15:
                        st.success(f"{note['note']}/20")
                    elif note['note'] >= 10:
                        st.info(f"{note['note']}/20")
                    else:
                        st.error(f"{note['note']}/20")
                with col_note3:
                    st.write(f"Moyenne classe: {note['moyenne_classe']}")
                st.markdown("---")
        
        with col2:
            # Calcul moyenne générale
            moyenne_gen = sum(n["note"] for n in notes) / len(notes)
            st.markdown("#### 📈 Synthèse")
            st.metric("Moyenne générale", f"{moyenne_gen:.1f}/20")
            st.metric("Classement", "8ème / 24", delta="Meilleure que la moyenne")
            
            # Derniers événements
            st.markdown("#### 📅 À venir")
            st.info("📝 Contrôle de Maths le 20/03")
            st.info("🏃 Cross du collège le 25/03")
    
    else:
        # Vue globale des enfants
        for enfant in parent["enfants"]:
            with st.container():
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.markdown(f"""
                    <div class="enfant-card" style="text-align: center;">
                        <div style="font-size: 2rem;">👨‍🎓</div>
                        <h4>{enfant['prenom']}</h4>
                        <p style="color: #666;">{enfant['classe']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"Voir détails - {enfant['prenom']}", key=f"voir_{enfant['id']}"):
                        st.session_state.enfant_selected = enfant
                        st.rerun()
                
                with col2:
                    # Afficher un aperçu des notes
                    notes = notes_enfants[enfant["id"]][enfant["prenom"]]
                    notes_str = " | ".join([f"{n['matiere']}: {n['note']}" for n in notes[:2]])
                    st.markdown(f"""
                    <div class="card">
                        <p><strong>📖 Aperçu des notes :</strong> {notes_str}...</p>
                        <p><strong>⚡ Notification :</strong> {enfant['notifications']} nouvelle(s) information(s)</p>
                    </div>
                    """, unsafe_allow_html=True)
            st.markdown("---")

# ==================== VOS INFORMATIONS ====================
elif st.session_state.menu_selection == "👤 Vos informations":
    st.markdown("### 👤 Vos informations personnelles")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="card">
            <h3>📋 Coordonnées</h3>
            <p><strong>Nom :</strong> James POTTER</p>
            <p><strong>Email :</strong> james.potter@email.com</p>
            <p><strong>Téléphone :</strong> 06 12 34 56 78</p>
            <p><strong>Adresse :</strong> 12 rue de l'École, 75000 Paris</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card">
            <h3>🏫 Informations scolaires</h3>
            <p><strong>Nombre d'enfants inscrits :</strong> 3</p>
            <p><strong>Classe(s) :</strong> 3ème, 6ème, CM2</p>
            <p><strong>Année scolaire :</strong> 2024-2025</p>
            <p><strong>Statut :</strong> ✅ À jour</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <h3>🔐 Sécurité</h3>
        <p>Dernière connexion : 15/03/2024 à 14h32</p>
        <button style="background: #2c3e66; color: white; border: none; padding: 8px 16px; border-radius: 8px;">Changer le mot de passe</button>
    </div>
    """, unsafe_allow_html=True)

# ==================== SITUATION FINANCIÈRE ====================
elif st.session_state.menu_selection == "💰 Situation financière":
    st.markdown("### 💰 Situation financière")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("💰 Total scolarité", f"{situation_financiere['total_scolarite']:.2f} €")
    with col2:
        st.metric("✅ Déjà payé", f"{situation_financiere['paye']:.2f} €")
    with col3:
        st.metric("⚠️ Reste à payer", f"{situation_financiere['reste']:.2f} €", delta="-30%", delta_color="inverse")
    
    st.markdown("---")
    st.markdown("#### 📅 Échéances à venir")
    
    for echeance in situation_financiere["echeances"]:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**{echeance['date']}**")
        with col2:
            st.write(f"{echeance['montant']:.2f} €")
        with col3:
            st.warning("En attente")
    
    st.markdown("#### ✅ Dernier paiement")
    st.info(f"""**Date :** {situation_financiere['dernier_paiement']['date']}  
**Montant :** {situation_financiere['dernier_paiement']['montant']:.2f} €  
**Statut :** {situation_financiere['dernier_paiement']['statut']}""")

# ==================== PAIEMENTS EN LIGNE ====================
elif st.session_state.menu_selection == "💳 Paiements en ligne":
    st.markdown("### 💳 Effectuer un paiement en ligne")
    
    montant = st.number_input("Montant à payer (€)", min_value=10.0, max_value=1000.0, value=325.0)
    
    col1, col2 = st.columns(2)
    with col1:
        carte = st.selectbox("Moyen de paiement", ["Visa", "Mastercard", "PayPal"])
    with col2:
        st.write("")
        st.write("")
        if st.button("💳 Payer maintenant", use_container_width=True):
            st.success("✅ Redirection vers la plateforme de paiement sécurisée...")
    
    st.markdown("---")
    st.markdown("#### 📜 Historique des paiements")
    
    historique = [
        {"date": "15/02/2024", "montant": "325.00 €", "statut": "Payé"},
        {"date": "15/01/2024", "montant": "325.00 €", "statut": "Payé"},
        {"date": "15/12/2023", "montant": "325.00 €", "statut": "Payé"},
    ]
    
    for paiement in historique:
        st.write(f"📅 {paiement['date']} - {paiement['montant']} - ✅ {paiement['statut']}")

# ==================== MESSAGERIE ====================
elif st.session_state.menu_selection == "💬 Messagerie":
    st.markdown("### 💬 Messagerie")
    st.markdown(f"**{len([m for m in messages if not m['lu']])} message(s) non lu(s)**")
    st.markdown("---")
    
    for msg in messages:
        with st.container():
            col1, col2 = st.columns([4, 1])
            with col1:
                if not msg["lu"]:
                    st.markdown(f"**📩 {msg['expediteur']}** - *{msg['date']}*")
                    st.markdown(f"**{msg['objet']}**")
                    st.markdown(f"{msg['contenu']}")
                    if st.button(f"Marquer comme lu", key=f"read_{msg['objet']}"):
                        msg["lu"] = True
                        st.rerun()
                else:
                    st.markdown(f"📨 **{msg['expediteur']}** - {msg['date']}")
                    st.markdown(f"*{msg['objet']}*")
            with col2:
                if not msg["lu"]:
                    st.markdown('<span class="notification-badge">Nouveau</span>', unsafe_allow_html=True)
            st.markdown("---")

# ==================== DOCUMENTS ====================
elif st.session_state.menu_selection == "📄 Documents":
    st.markdown("### 📄 Documents téléchargeables")
    
    for doc in documents:
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            st.write(f"**{doc['nom']}**")
        with col2:
            st.write(doc['type'])
        with col3:
            if st.button(f"📥 Télécharger", key=doc['nom']):
                st.info(f"Téléchargement de {doc['nom']}...")
        st.markdown("---")

# ==================== CONTACTER L'ÉTABLISSEMENT ====================
elif st.session_state.menu_selection == "📞 Contacter l'établissement":
    st.markdown("### 📞 Contacter l'établissement")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="card">
            <h3>📞 Par téléphone</h3>
            <p><strong>Standard :</strong> 01 23 45 67 89</p>
            <p><strong>Secrétariat :</strong> 01 23 45 67 90</p>
            <p><strong>Vie scolaire :</strong> 01 23 45 67 91</p>
            <p><em>Horaires : 9h-12h / 14h-17h</em></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card">
            <h3>✉️ Par email</h3>
            <p><strong>Administration :</strong> contact@a-plim.fr</p>
            <p><strong>Direction :</strong> direction@a-plim.fr</p>
            <p><strong>Enseignants :</strong> profs@a-plim.fr</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("#### 📝 Envoyer un message")
    with st.form("contact_form"):
        sujet = st.selectbox("Sujet", ["Administratif", "Pédagogique", "Financier", "Autre"])
        message = st.text_area("Votre message", height=150)
        if st.form_submit_button("Envoyer"):
            st.success("✅ Votre message a été envoyé. Vous recevrez une réponse sous 48h.")

# ==================== AUTRES MENUS SIMPLES ====================
elif st.session_state.menu_selection == "📁 Espaces de travail":
    st.markdown("### 📁 Espaces de travail collaboratifs")
    st.info("⚙️ Fonctionnalité à venir. Bientôt, vous pourrez accéder aux espaces de partage avec les enseignants.")
    
elif st.session_state.menu_selection == "📜 Attestation d'assurance scolaire":
    st.markdown("### 📜 Attestation d'assurance scolaire")
    
    st.markdown("""
    <div class="card">
        <h3>Attestation pour l'année 2024-2025</h3>
        <p>L'élève <strong>Harry POTTER</strong>, scolarisé à l'Ensemble Scolaire APLIM, est couvert par une assurance scolaire.</p>
        <p><strong>Numéro d'attestation :</strong> ASS-2024-12548</p>
        <p><strong>Validité :</strong> du 01/09/2024 au 31/08/2025</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("📄 Télécharger l'attestation PDF"):
        st.info("Génération du PDF...")

# ==================== ATTESTATION ASSURANCE (autre menu similaire) ====================
elif st.session_state.menu_selection == "📜 Attestation d'assurance scolaire":
    st.markdown("### 📜 Attestation d'assurance scolaire")
    st.markdown("""
    <div class="card">
        <h3>Attestation pour l'année 2024-2025</h3>
        <p>L'élève <strong>Harry POTTER</strong>, scolarisé à l'Ensemble Scolaire APLIM, est couvert par une assurance scolaire.</p>
        <p><strong>Numéro d'attestation :</strong> ASS-2024-12548</p>
        <p><strong>Validité :</strong> du 01/09/2024 au 31/08/2025</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("📄 Télécharger l'attestation PDF"):
        st.info("Génération du PDF...")

# ==================== PIED DE PAGE ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; font-size: 0.8rem; padding: 1rem;">
    Ensemble Scolaire APLIM - Tous droits réservés
</div>
""", unsafe_allow_html=True)