import random
from image_effects import apply_effects_based_on_name

# Define the configuration for all parameters and their potential options
parameters_config = {
    'pixelate': {
        'block_size': (1, 100, 10)
    },
    'horizontal_glitch': {
        'glitch_chance': (0.0, 1.0, 0.1),
        'block_size': (1, 100, 10)
    },
    'vertical_glitch': {
        'glitch_chance': (0.0, 1.0, 0.1),
        'block_size': (1, 100, 10)
    },
    'color_scale_effect': {
        'color_scale': [
            "none", "grayscale", "sepia", "magma", "inferno", "plasma",
            "viridis", "cividis", "rocket", "mako", "turbo"
        ]
    },
    'overlay_effect': {
        'overlay': ["vignette", "light_leak"]
    },
    'reduce_colors': {
        'num_colors': (1, 100, 6)
    },
    'kaleidoscope_effect': {
        'kaleidoscope_slices': (2, 20, 8),
        'kaleidoscope_angle': (0, 360, 0),
        'kaleidoscope_slice_angle': (0, 360, 360)
    },
    'noise': {
        'grain_size': (1, 100, 10),
        'noise_type': ["grain", "speckle", "gaussian", "s&p", "poisson"]
    },
    'edges': {
        'sigma': (0.0, 10.0, 1.0)
    },
    'erosion': {
        'selem_shape': ["disk", "square", "cube"],
        'selem_size': (1, 20, 5)
    },
    'barrel_distortion': {
        'k': (0.0, 10.0, 1.0)
    },
    'vintage_effect': {
        'vignette_intensity': (0.0, 10.0, 1.0),
        'color_intensity': (0.0, 10.0, 1.0)
    },
    'halftone': {
        'scale': (0.1, 20.0, 10.0)
    }
}

def randomize_parameters(debug=False):
    params = {}
    debug_info = {'selected_effects': [], 'parameters': {}}
    effects_list = list(parameters_config.keys())
    num_effects_to_apply = max(1, random.randint(len(effects_list) // 2, len(effects_list)))
    selected_effects = random.sample(effects_list, k=num_effects_to_apply)
    debug_info['selected_effects'] = selected_effects

    for effect in selected_effects:
        effect_params = parameters_config[effect]
        for param, value in effect_params.items():
            if isinstance(value, list):
                chosen_value = random.choice(value)
                params[f"{effect}_{param}"] = chosen_value
                debug_info['parameters'][f"{effect}_{param}"] = chosen_value
            else:
                min_val, max_val, _ = value
                if isinstance(min_val, float):
                    chosen_value = random.uniform(min_val, max_val)
                else:
                    chosen_value = random.randint(min_val, max_val)
                params[f"{effect}_{param}"] = chosen_value
                debug_info['parameters'][f"{effect}_{param}"] = chosen_value

    params['effects_order'] = selected_effects
    return (params, debug_info) if debug else params


def apply_glitch_effects(image, params):
    effects_order = params.get('effects_order', list(parameters_config.keys()))
    
    for effect in effects_order:
        # Prepare parameters specifically for this effect
        func_params = {k.replace(f"{effect}_", ""): v for k, v in params.items() if k.startswith(effect)}
        print(f"Final parameters for function call: {image}, {effect}, {func_params}")
        
        if func_params:  # Only apply if parameters are available
            image = apply_effects_based_on_name(image, effect, func_params)
        else:
            print(f"No parameters provided for {effect}, skipping.")

    return image


