import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from services.database_service import get_all_pets, get_connection

def render_analytics_dashboard():
    """
    Retrieves database records, loads them into pandas DataFrames,
    and plots beautiful dark-themed charts with Plotly.
    """
    pets = get_all_pets()
    if not pets:
        st.info("Add some pets to view analytics!")
        return

    # Create Pet DataFrame
    df_pets = pd.DataFrame(pets)
    
    # Connect directly to load vaccinations data
    conn = get_connection()
    df_vac = pd.read_sql_query("SELECT v.*, p.name as pet_name FROM vaccinations v JOIN pets p ON v.pet_id = p.id", conn)
    conn.close()

    st.subheader("📈 Health & System Analytics")

    # Column layout for charts
    col1, col2 = st.columns(2)

    with col1:
        # Chart 1: Species Distribution
        species_counts = df_pets['species'].value_counts().reset_index()
        species_counts.columns = ['Species', 'Count']
        
        fig_species = px.pie(
            species_counts, 
            values='Count', 
            names='Species',
            title='Pet Species Distribution',
            color_discrete_sequence=['#fb923c', '#14b8a6'] # Orange and Teal
        )
        
        # Style chart for dark mode
        fig_species.update_layout(
            paper_bgcolor='rgba(30, 41, 59, 0.5)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#e2e8f0',
            title_font_family='Outfit',
            margin=dict(t=40, b=10, l=10, r=10)
        )
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.plotly_chart(fig_species, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        # Chart 2: Vaccination Status
        if not df_vac.empty:
            vac_status = df_vac['status'].value_counts().reset_index()
            vac_status.columns = ['Status', 'Count']
            
            fig_vac = px.bar(
                vac_status,
                x='Status',
                y='Count',
                title='Vaccination Log Progress',
                color='Status',
                color_discrete_map={'Completed': '#10b981', 'Pending': '#ef4444'} # Green and Red
            )
            
            fig_vac.update_layout(
                paper_bgcolor='rgba(30, 41, 59, 0.5)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#e2e8f0',
                title_font_family='Outfit',
                xaxis_title="",
                yaxis_title="Total Count",
                margin=dict(t=40, b=10, l=10, r=10),
                showlegend=False
            )
            
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.plotly_chart(fig_vac, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="glass-card" style="height: 280px; display: flex; align-items: center; justify-content: center; color: #94a3b8;">No vaccinations logged yet.</div>', unsafe_allow_html=True)

    # Full width chart: Age vs Weight analysis
    fig_scatter = px.scatter(
        df_pets,
        x='age',
        y='weight',
        color='species',
        hover_name='name',
        text='name',
        title='Pet Age vs. Weight Matrix',
        labels={'age': 'Age (Years)', 'weight': 'Weight (kg)', 'species': 'Species'},
        color_discrete_sequence=['#fb923c', '#14b8a6']
    )
    
    fig_scatter.update_traces(marker=dict(size=12, line=dict(width=1, color='white')), textposition='top center')
    fig_scatter.update_layout(
        paper_bgcolor='rgba(30, 41, 59, 0.5)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#e2e8f0',
        title_font_family='Outfit',
        margin=dict(t=40, b=10, l=10, r=10),
        xaxis=dict(gridcolor='rgba(255, 255, 255, 0.05)'),
        yaxis=dict(gridcolor='rgba(255, 255, 255, 0.05)')
    )
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.plotly_chart(fig_scatter, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
