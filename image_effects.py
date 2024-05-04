import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops
from skimage import feature, morphology, util, filters
from skimage.morphology import square, disk, cube
import matplotlib.pyplot as plt
import scipy.ndimage
import tempfile

def apply_effects_based_on_name(image, effect_name, params):
    if effect_name in globals():
        effect_func = globals()[effect_name]
        # Directly pass the params dictionary
        image = effect_func(image, params)
    return image


def create_effect_gif(image, params, num_frames, frame_rate):
    frames = []
    for i in range(num_frames):
        modified_params = adjust_params_for_frame(params, i, num_frames)
        frame = apply_effects_based_on_name(image.copy(), 'apply_glitch_effects', modified_params)
        frames.append(frame)

    # Save the frames as a GIF
    with tempfile.NamedTemporaryFile(delete=False, suffix='.gif') as tmp_file:
        frames[0].save(tmp_file.name, save_all=True, append_images=frames[1:], optimize=False, duration=1000/frame_rate, loop=0)
        return tmp_file.name

def adjust_params_for_frame(params, current_frame, total_frames):
    # Example logic to linearly interpolate parameter values over frames
    # This assumes each effect parameter can be interpolated; customize as needed
    adjusted_params = {}
    for key, value in params.items():
        if isinstance(value, tuple):  # Assuming tuple contains (min, max, default)
            start, end, _ = value
            interpolated_value = start + (end - start) * (current_frame / total_frames)
            adjusted_params[key] = interpolated_value
        else:
            adjusted_params[key] = value  # Non-interpolatable values are kept as is
    return adjusted_params



# ----------------
# Effect functions
# ----------------

def generate_random_colors(num_colors):
    return [(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)) for _ in range(num_colors)]

def pixelate(image, params):
    block_size = params.get('block_size', 10)  # Default if not provided
    width, height = image.size
    image = image.resize((width // block_size, height // block_size), Image.NEAREST)
    return image.resize((width, height), Image.NEAREST)

def color_scale_effect(image, params):
    # Retrieve the color scale from the params dictionary
    color_scale = params.get('color_scale', 'grayscale')

    # Convert the image to grayscale first to ensure compatibility with color mapping
    if image.mode != 'L':
        image = ImageOps.grayscale(image)
    
    # Apply the color scale based on the selection
    if color_scale == 'grayscale':
        # Simply convert the grayscale image back to RGB
        return image.convert('RGB')
    elif color_scale == 'sepia':
        # Create a sepia-tone effect
        sepia_filter = ImageOps.colorize(image, '#704214', '#C08552')
        return Image.blend(image.convert('RGB'), sepia_filter, 0.5)
    else:
        # Apply a matplotlib colormap
        try:
            # Ensure the colormap exists
            colormap = plt.get_cmap(color_scale)
            # Convert the image to a numpy array
            np_image = np.array(image)
            # Normalize the image array to 0-1
            np_image = np_image / 255.0
            # Apply the colormap (which produces RGBA)
            colored_image = colormap(np_image)
            # Convert RGBA to RGB by dropping the A channel
            colored_image = (colored_image[..., :3] * 255).astype(np.uint8)
            # Convert the numpy array back to an image
            return Image.fromarray(colored_image, 'RGB')
        except ValueError:
            print(f"Color scale '{color_scale}' is not recognized.")
            return image

def overlay_effect(image, params):
    overlay = params.get('overlay', 'none')
    width, height = image.size
    if overlay == "vignette":
        mask = Image.new("L", (width, height), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, width, height), fill=255)
        return ImageOps.colorize(mask, "black", "white")
    elif overlay == "light_leak":
        light_leak = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(light_leak)
        for _ in range(10):
            x = random.randint(0, width)
            y = random.randint(0, height)
            r = random.randint(10, 200)
            color = (255, 255, 255, random.randint(64, 128))
            draw.ellipse((x - r, y - r, x + r, y + r), fill=color)
        return Image.alpha_composite(image.convert("RGBA"), light_leak).convert("RGB")

def horizontal_glitch(image, params):
    block_size = params.get('block_size', 10)
    glitch_chance = params.get('glitch_chance', 0.5)
    width, height = image.size
    for y in range(0, height, block_size):
        if random.random() < glitch_chance:
            shift = random.randint(-block_size, block_size)
            glitched_block = image.crop((0, y, width, y + block_size))
            image.paste(glitched_block, (shift, y))
    return image

def vertical_glitch(image, params):
    block_size = params.get('block_size', 10)
    glitch_chance = params.get('glitch_chance', 0.5)
    width, height = image.size
    for x in range(0, width, block_size):
        if random.random() < glitch_chance:
            shift = random.randint(-block_size, block_size)
            glitched_block = image.crop((x, 0, x + block_size, height))
            image.paste(glitched_block, (x, shift))
    return image

def reduce_colors(image, params):
    num_colors = params.get('num_colors', 256)
    return image.quantize(colors=num_colors).convert("RGB")

def kaleidoscope_effect(image, params):
    num_slices = params.get('kaleidoscope_slices', 10)
    rotation_angle = params.get('kaleidoscope_angle', 0)
    slice_angle = params.get('kaleidoscope_slice_angle', 360)
    width, height = image.size
    mask = Image.new("1", (width, height), 0)
    ImageDraw.Draw(mask).pieslice((0, 0, width, height), 90, 90 + (slice_angle // num_slices), fill=1)
    base_slice = Image.composite(image, Image.new("RGB", (width, height)), mask)
    kaleidoscope_image = Image.new("RGB", base_slice.size)
    for i in range(num_slices):
        kaleidoscope_image.paste(base_slice.rotate(i * (slice_angle // num_slices) + rotation_angle, resample=Image.BICUBIC), mask=base_slice.rotate(i * (slice_angle // num_slices) + rotation_angle, resample=Image.BICUBIC).convert("L"))
    return kaleidoscope_image.resize((width, height), resample=Image.BICUBIC)

def noise(image, params):
    grain_size = params.get('grain_size', 10)
    noise_type = params.get('noise_type', 'grain')
    if noise_type in ["grain", "speckle"]:
        noise_img = Image.new("L", image.size)
        draw = ImageDraw.Draw(noise_img)
        for _ in range(int(grain_size * np.product(image.size) / 100)):
            draw.point((random.randint(0, image.width), random.randint(0, image.height)), fill=random.choice([0, 255]))
        noise_img = noise_img.convert("RGB")  # Convert the noise image to RGB
        return ImageChops.add(image, noise_img, scale=0.5) if noise_type == "grain" else ImageChops.multiply(image, noise_img)
    elif noise_type == "gaussian":
        return image.filter(ImageFilter.GaussianBlur(grain_size))
    elif noise_type == "poisson":
        return image.filter(ImageFilter.ModeFilter(grain_size))
    elif noise_type == "s&p":
        return image.filter(ImageFilter.MedianFilter(grain_size))

def erosion(image, params):
    selem_shape = params.get('selem_shape')
    selem_size = params.get('selem_size', 1)
    if selem_shape == 'cube':  # Assuming 'cube' was meant to be a square
        selem = morphology.square(selem_size)
    else:
        selem = getattr(morphology, selem_shape)(selem_size)
    eroded = morphology.erosion(np.array(ImageOps.grayscale(image)), selem)
    return Image.fromarray(eroded)


def vintage_effect(image, params):
    vignette_intensity = params.get('vignette_intensity', 0.5)
    color_intensity = params.get('color_intensity', 0.5)
    sepia_filter = ImageOps.colorize(ImageOps.grayscale(image), "#704238", "#C0B283")
    image = Image.blend(image, sepia_filter, color_intensity)
    vignette = Image.new("L", image.size, 0)
    ImageDraw.Draw(vignette).ellipse((0, 0, image.width, image.height), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(image.width // 2)).convert("1").point(lambda p: p * vignette_intensity)
    return Image.composite(image, Image.new("RGB", image.size), vignette)

def halftone(image, params):
    scale = params.get('scale', 3)
    np_image = np.array(ImageOps.grayscale(image))

    # Use Otsu's method to find an optimal threshold to convert the image to binary
    # This automatically determines a threshold that might be more suitable than the mean-based approach
    threshold = filters.threshold_otsu(np_image)

    # Apply threshold, adjusted by scale for finer control
    threshold_adjusted = threshold / scale
    halftoned_image = util.img_as_ubyte(np_image > threshold_adjusted)

    return Image.fromarray(halftoned_image)

def posterize(image, params):
    levels = params.get('levels', 4)
    return ImageOps.posterize(image, levels)

def unsharp_mask(image, params):
    sigma = params.get('sigma', 1.0)
    return image.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=sigma))

def edges(image, params):
    sigma = params.get('sigma', 1.0)
    # Convert the image to grayscale and then to a numpy array
    gray_image = np.array(ImageOps.grayscale(image))
    
    # Perform Canny edge detection which returns a boolean array
    edge_array = feature.canny(gray_image, sigma=sigma)
    
    # Convert boolean array to a uint8 array with values 0 or 255
    edge_image = (edge_array * 255).astype(np.uint8)
    
    # Convert the numpy array back to a PIL image
    return Image.fromarray(edge_image)

def barrel_distortion(image, params):
    k = params.get('k', 1.0)
    width, height = image.size

    # Create grid coordinates
    x, y = np.meshgrid(np.arange(width), np.arange(height))

    # Normalize x, y to be in the range of -1 to 1, where 0 is the center
    x = (x - width / 2) / (width / 2)
    y = (y - height / 2) / (height / 2)

    # Compute radial coordinate
    r = np.sqrt(x ** 2 + y ** 2)
    theta = np.arctan2(y, x)

    # Apply barrel distortion formula
    r_distorted = r * (1 + k * r ** 2)

    # Convert distorted radial coordinate back to pixel coordinates
    x_distorted = width / 2 + r_distorted * np.cos(theta) * (width / 2)
    y_distorted = height / 2 + r_distorted * np.sin(theta) * (height / 2)

    # Use map_coordinates to remap the pixels
    distorted_image = np.zeros_like(np.array(image))
    for i in range(3):  # Assuming image has three channels; adapt as necessary
        distorted_image[..., i] = scipy.ndimage.map_coordinates(np.array(image)[..., i], [y_distorted.ravel(), x_distorted.ravel()], order=1).reshape(height, width)

    # Convert numpy array back to PIL Image
    return Image.fromarray(distorted_image)
