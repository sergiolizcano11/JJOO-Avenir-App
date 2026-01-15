import streamlit as st
import pandas as pd
import os

# CONFIGURACIÓN DE LA PÁGINA
st.set_page_config(page_title="JO Avenir - Alliance", page_icon="🏅")

# TÍTULO Y ODD
st.title("🏅 JO de l'Avenir: L'Alliance Olympique")
st.markdown("**ODD 10 & 16:** Inclusión, justicia y decisiones democráticas.")

# GESTIÓN DE DATOS (Simulación con CSV para la clase)
FILE_ELEVES = 'eleves.csv'
FILE_PROPOSALS = 'propositions.csv'

# Función para cargar datos
def load_data(filename, columns):
    if not os.path.exists(filename):
        return pd.DataFrame(columns=columns)
    return pd.read_csv(filename)

# Función para guardar datos
def save_data(df, filename):
    df.to_csv(filename, index=False)

# Cargar bases de datos
df_eleves = load_data(FILE_ELEVES, ['Pseudo', 'Force', 'Faiblesse'])
df_proposals = load_data(FILE_PROPOSALS, ['Demandeur', 'Partenaire', 'Justification', 'Votes_Pour', 'Votes_Contre'])

# --- MENU DE NAVEGACIÓN ---
menu = st.sidebar.radio("Navigation", ["1. Mon Profil", "2. Marché des Talents", "3. Le Conseil (Vote)"])

# --- SECCIÓN 1: CREAR PERFIL ---
if menu == "1. Mon Profil":
    st.header("👤 Création du Profil")
    with st.form("profil_form"):
        pseudo = st.text_input("Ton Pseudonyme (Anonyme)")
        force = st.selectbox("Ma plus grande force", ["Vitesse", "Force", "Stratégie", "Organisation", "Mental"])
        faiblesse = st.text_input("Mon point faible (honnêtement)")
        
        submitted = st.form_submit_button("Enregistrer mon profil")
        
        if submitted and pseudo and faiblesse:
            new_data = pd.DataFrame([[pseudo, force, faiblesse]], columns=['Pseudo', 'Force', 'Faiblesse'])
            df_eleves = pd.concat([df_eleves, new_data], ignore_index=True)
            save_data(df_eleves, FILE_ELEVES)
            st.success(f"Bienvenue, {pseudo} ! Tu es inscrit.")

# --- SECCIÓN 2: BUSCAR ALIANZA ---
elif menu == "2. Marché des Talents":
    st.header("🤝 Chercher une Alliance")
    st.info("Cherche quelqu'un qui complète tes faiblesses.")
    
    # Mostrar tabla de alumnos
    st.dataframe(df_eleves)
    
    st.subheader("Proposer une équipe")
    me = st.selectbox("Je suis...", df_eleves['Pseudo'].unique())
    partner = st.selectbox("Je veux faire équipe avec...", df_eleves['Pseudo'].unique())
    
    # LA JUSTIFICACIÓN (Clave pedagógica)
    justification = st.text_area("Pourquoi ? (Argumentez en français : car, parce que, mais...)")
    
    if st.button("Soumettre au Conseil"):
        if len(justification) < 20:
            st.error("⚠️ L'argumentation est trop courte. Expliquez mieux la complémentarité.")
        elif me == partner:
            st.error("⚠️ Tu ne peux pas faire équipe avec toi-même !")
        else:
            new_prop = pd.DataFrame([[me, partner, justification, 0, 0]], 
                                    columns=['Demandeur', 'Partenaire', 'Justification', 'Votes_Pour', 'Votes_Contre'])
            df_proposals = pd.concat([df_proposals, new_prop], ignore_index=True)
            save_data(df_proposals, FILE_PROPOSALS)
            st.success("Proposition envoyée au Conseil !")

# --- SECCIÓN 3: VOTACIÓN ---
elif menu == "3. Le Conseil (Vote)":
    st.header("⚖️ Le Conseil de Validation")
    
    if df_proposals.empty:
        st.write("Aucune proposition pour le moment.")
    else:
        for index, row in df_proposals.iterrows():
            with st.expander(f"Alliance: {row['Demandeur']} + {row['Partenaire']}"):
                st.write(f"📜 **Argument:** {row['Justification']}")
                
                col1, col2, col3 = st.columns(3)
                if col1.button(f"👍 Valider", key=f"yes_{index}"):
                    df_proposals.at[index, 'Votes_Pour'] += 1
                    save_data(df_proposals, FILE_PROPOSALS)
                    st.rerun()
                
                if col2.button(f"👎 Revoir", key=f"no_{index}"):
                    df_proposals.at[index, 'Votes_Contre'] += 1
                    save_data(df_proposals, FILE_PROPOSALS)
                    st.rerun()
                
                st.metric("Résultat", f"{row['Votes_Pour']} Pour / {row['Votes_Contre']} Contre")