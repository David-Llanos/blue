from google import genai
import json

def check_video_access(client):
    """Check if video generation is available"""
    video_models = get_available_video_models(client)
    if video_models:
        print(f"Video generation available with {len(video_models)} models")
        for model in video_models:
            print(f"  - {model}")
        return True
    else:
        print("Video generation not available in your current API access")
        print("You can still generate storyboards and prompts for use with other tools")
        return False

def generate_storyboard(client, topic):
    """Generate 16 scenes for a storyboard from a topic"""
    prompt = f"""Create a detailed 16-scene storyboard for a video about '{topic}'.
    
    Format each scene as:
    Scene X: [Brief description of what happens]
    
    Make it engaging and cinematic with clear visual progression."""
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt]
    )
    
    return response.text

def create_video_prompt(client, topic, storyboard):
    """Create overall video generation prompt"""
    prompt = f"""Based on this topic: '{topic}' and storyboard:
    {storyboard}
    
    Create a single, cohesive video generation prompt that captures the essence of all scenes.
    Keep it under 500 characters for video generation."""
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt]
    )
    
    return response.text

def create_scene_prompts(client, storyboard):
    """Create individual prompts for each scene"""
    prompt = f"""Convert each scene from this storyboard into a detailed video generation prompt:
    {storyboard}
    
    Format as:
    Scene X Prompt: [Detailed visual description for video generation]
    
    Each prompt should be cinematic and under 200 characters."""
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt]
    )
    
    return response.text

def automate_video_creation(client, topic):
    """Complete automated video creation pipeline"""
    print(f"Creating video content for topic: {topic}")
    
    # Step 1: Generate storyboard
    print("\n1. Generating 16-scene storyboard...")
    storyboard = generate_storyboard(client, topic)
    print(storyboard)
    
    # Step 2: Create overall video prompt
    print("\n2. Creating overall video prompt...")
    video_prompt = create_video_prompt(client, topic, storyboard)
    print(video_prompt)
    
    # Step 3: Create individual scene prompts
    print("\n3. Creating individual scene prompts...")
    scene_prompts = create_scene_prompts(client, storyboard)
    print(scene_prompts)
    
    return {
        'topic': topic,
        'storyboard': storyboard,
        'video_prompt': video_prompt,
        'scene_prompts': scene_prompts
    }

def get_available_video_models(client):
    """Get list of available video generation models"""
    models = client.models.list()
    video_models = [m.name for m in models if 'veo' in m.name.lower() or 'video' in m.name.lower()]
    return video_models

def generate_video(client, prompt, filename=None):
    """Generate video using available Veo model"""
    video_models = get_available_video_models(client)
    
    if not video_models:
        print("No video generation models available in your API access")
        return None
    
    print("Available video models:")
    for model in video_models:
        print(f"  - {model}")
    
    # Use the best available video model (full model path)
    preferred_models = [
        'models/veo-3.1-generate-preview',
        'models/veo-3.0-generate-001', 
        'models/veo-2.0-generate-001'
    ]
    
    model_to_use = None
    for preferred in preferred_models:
        if preferred in video_models:
            model_to_use = preferred
            break
    
    if not model_to_use:
        model_to_use = video_models[0]
    
    try:
        print(f"Attempting video generation with {model_to_use}...")
        response = client.models.generate_content(
            model=model_to_use,
            contents=[prompt]
        )
        
        for part in response.parts:
            if part.inline_data is not None:
                if filename:
                    with open(filename, 'wb') as f:
                        f.write(part.inline_data.data)
                print(f"Video generated successfully with {model_name}")
                return part.inline_data
                
    except Exception as e:
        print(f"Video generation failed: {e}")
        print("Video generation not available with current API access")
        return None