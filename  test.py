import numpy as np
from PIL import Image, ImageOps
import matplotlib.pyplot as plt

# Create a simple grayscale image
width, height = 300, 300
gray_image = Image.new('L', (width, height))

# Draw a gradient
for i in range(width):
    for j in range(height):
        gray_image.putpixel((i, j), int(255 * i / width))

# Convert to RGB to apply colormap
gray_image = gray_image.convert('RGB')

# Function to apply color scale
def test_color_scale_effect(image, color_scale):
    # Convert to numpy array
    np_image = np.array(ImageOps.grayscale(image))

    # Apply colormap
    colormap = plt.get_cmap(color_scale)
    colored_image = colormap(np_image / 255)[:, :, :3]  # Normalize and remove alpha channel
    final_image = Image.fromarray((colored_image * 255).astype(np.uint8))

    return final_image

# Test with 'viridis'
color_mapped_image = test_color_scale_effect(gray_image, 'viridis')
color_mapped_image.show()

