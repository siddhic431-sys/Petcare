import streamlit as st
import os
from PIL import Image

def render_upload_widget():
    """
    Renders a file uploader with a premium scanner visual overlay.
    Also provides pre-loaded sample images for instant testing.
    """
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <p style="color: #94a3b8; font-size: 1rem;">Upload a clear close-up photo of your pet (Dog or Cat) to analyze and identify their breed.</p>
        </div>
    """, unsafe_allow_html=True)

    # Sample images for testing
    col1, col2, col3 = st.columns(3)
    sample_selected = None
    
    # Store standard sample images in session state if they clicked them
    if 'selected_sample' not in st.session_state:
        st.session_state['selected_sample'] = None

    with col1:
        if st.button("🐶 Golden Retriever (Max)", use_container_width=True):
            st.session_state['selected_sample'] = "golden_retriever"
            
    with col2:
        if st.button("🐱 Siamese Cat (Luna)", use_container_width=True):
            st.session_state['selected_sample'] = "siamese_cat"
            
    with col3:
        if st.button("🐶 French Bulldog (Rocky)", use_container_width=True):
            st.session_state['selected_sample'] = "french_bulldog"
            
    st.markdown("<p style='text-align: center; color: #64748b; margin: 10px 0;'>— OR —</p>", unsafe_allow_html=True)
    
    # Reset sample if they upload their own file
    uploaded_file = st.file_uploader(
        "Choose an image file...", 
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        st.session_state['selected_sample'] = None
        try:
            image = Image.open(uploaded_file)
            return image, uploaded_file.name
        except Exception as e:
            st.error(f"Error reading image: {e}")
            return None, ""
            
    # Check if a sample was selected
    if st.session_state['selected_sample']:
        sample_name = st.session_state['selected_sample']
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # Create a mock/empty image to stand in, or check if we have one
        # Let's generate a placeholder or load a color block if file does not exist
        # To make it beautiful, we can create a colored solid PIL Image with a text label
        from PIL import ImageDraw, ImageFont
        img = Image.new('RGB', (400, 300), color = (30, 41, 59))
        d = ImageDraw.Draw(img)
        d.text((120, 140), f"Sample: {sample_name.replace('_', ' ').title()}", fill=(249, 115, 22))
        
        return img, f"{sample_name}.jpg"
        
    return None, ""

def render_scanning_preview(image):
    """Displays the image inside a glass card with a moving radar scan bar."""
    st.markdown('<div class="scan-container">', unsafe_allow_html=True)
    st.markdown('<div class="scan-bar"></div>', unsafe_allow_html=True)
    st.image(image, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
