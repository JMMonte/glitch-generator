import io
from PIL import Image
import subprocess
import tempfile
import os
import streamlit as st
from parameters import randomize_parameters, parameters_config, apply_glitch_effects
from image_effects import create_effect_gif

# Set page configuration
st.set_page_config(page_title="Glitch Art Generator", page_icon="🎨", layout="wide", initial_sidebar_state="expanded")

def display_and_download(image, display_col, sidebar, caption):
    display_col.image(image, caption=caption, use_column_width=True)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    sidebar.download_button(
        f"Download {caption}",
        buffer.getvalue(), 
        f"{caption.lower().replace(' ', '_')}.png",
        "image/png"
        )

def convert_heic_to_jpeg(uploaded_bytes):
    # Create a temporary file to store the HEIC image
    with tempfile.NamedTemporaryFile(delete=False, suffix='.heic') as tmp_file:
        tmp_file.write(uploaded_bytes)
        tmp_file_path = tmp_file.name
    
    try:
        # Use ImageMagick to convert the HEIC file to JPEG and output to stdout
        process = subprocess.run(
            ['magick', 'convert', tmp_file_path, 'jpeg:-'],  # Output JPEG to stdout
            stdout=subprocess.PIPE
        )
        # Read the image data from stdout and load it into PIL
        image_data = io.BytesIO(process.stdout)
        image = Image.open(image_data)
        return image
    finally:
        # Ensure the temporary file is deleted after conversion
        os.remove(tmp_file_path)



# Main title
st.title("Glitch Art Generator")

# Sidebar setup
sidebar = st.sidebar

# Selection of effects order, allowing user to choose which effects to configure
effect_options = list(parameters_config.keys())  # All available effects from the config
effects_order = sidebar.multiselect("Effects Order", options=effect_options, default=["pixelate", "horizontal_glitch"])

# Main columns for image upload and display
col1, col2 = st.columns(2)
uploaded_file = st.file_uploader("Choose an Image", type=["jpg", "jpeg", "png", "heic"])

if uploaded_file is not None:
    if uploaded_file.type == "image/heic":
        input_image = convert_heic_to_jpeg(uploaded_file.getvalue()).convert("RGB")
    else:
        input_image = Image.open(uploaded_file).convert("RGB")

    col1.write(f"Image mode: {input_image.mode}")
    col1.image(input_image, caption="Input Image", use_column_width=True)

    # Initialize parameters dict to store the parameters from UI
    params = {}

    # Display an expander for each selected effect and add parameter controls
    for effect in effects_order:
        with sidebar.expander(effect.replace('_', ' ').capitalize()):
            effect_params = parameters_config[effect]
            for param, val in effect_params.items():
                unique_key = f"{effect}_{param}"  # Unique key for each widget
                if isinstance(val, list):
                    params[unique_key] = st.selectbox(param.replace('_', ' ').capitalize(), options=val, key=unique_key)
                else:
                    min_val, max_val, default = val
                    params[unique_key] = st.slider(param.replace('_', ' ').capitalize(), 
                                                min_value=min_val, max_value=max_val, 
                                                value=default, key=unique_key)

    # Action buttons at the bottom of the sidebar
    randomize = sidebar.button("Randomize Effects")
    apply_glitch = sidebar.button("Apply Glitch Effects")

    if randomize:
        params, debug_info = randomize_parameters(debug=True)
        st.json(debug_info)  # Always display the debug information
        try:
            # Correct function to apply the effects as per your implementation
            glitched_image = apply_glitch_effects(input_image.copy(), params)
            display_and_download(glitched_image, col2, sidebar, "Randomized Glitched Image")
        except Exception as e:
            st.error(f"Error applying effects: {e}")

    if apply_glitch:
        glitched_image = apply_glitch_effects(input_image.copy(), params)
        display_and_download(glitched_image, col2, sidebar, "Glitched Image")

    # GIF creation settings
    st.sidebar.header("GIF Settings")
    num_frames = st.sidebar.number_input("Number of Frames", min_value=2, max_value=30, value=10)
    frame_rate = st.sidebar.number_input("Frame Rate (FPS)", min_value=1, max_value=30, value=15)
    compression_level = st.sidebar.select_slider("Compression Level", options=[1, 2, 3, 4, 5], value=3)

    create_gif = st.sidebar.button("Create GIF")
    if create_gif:
        try:
            gif_path = create_effect_gif(input_image, params, num_frames, frame_rate)
            with open(gif_path, "rb") as file:
                st.sidebar.download_button("Download GIF", file, file_name="glitch_art.gif", mime="image/gif")
        except Exception as e:
            st.error(f"Error creating GIF: {e}")
