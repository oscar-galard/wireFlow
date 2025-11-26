import os
import sys
import yaml
import json
from dotenv import load_dotenv
from langchain_deepseek.chat_models import ChatDeepSeek
from jinja2 import Environment, FileSystemLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

# --- 1. Setup ---
load_dotenv()
if not os.getenv("DEEPSEEK_API_KEY"):
    print("ERROR: DEEPSEEK_API_KEY not found in environment variables.")
    sys.exit(1)

# --- 2. Define the desired JSON structure for AI output ---
class LandingPageContent(BaseModel):
    hero_title: str = Field(description="A concise and impactful headline.")
    hero_paragraph: str = Field(description="A brief and engaging paragraph for the hero section.")
    hero_cta_text: str = Field(description="A compelling Call To Action text for a button, max 3 words.")
    section_1_title: str = Field(description="Title for the 'Problem Amplification' section.")
    section_1_paragraph: str = Field(description="Paragraph for the 'Problem Amplification' section focusing on common challenges.")
    section_2_title: str = Field(description="Title for the 'Result Demonstration' section.")
    section_2_paragraph: str = Field(description="Paragraph for the 'Result Demonstration' section showing solution benefits.")
    section_3_title: str = Field(description="Title for the 'Object Removal' section.")
    section_3_paragraph: str = Field(description="Paragraph for the 'Object Removal' section explaining what obstacles are removed.")
    section_4_title: str = Field(description="Title for the 'Proof Stacking' section.")
    section_4_paragraph: str = Field(description="Paragraph for the 'Proof Stacking' section providing evidence or benefits.")
    section_5_title: str = Field(description="Title for the 'Simple Next Step' section.")
    section_5_paragraph: str = Field(description="Paragraph for the 'Simple Next Step' section guiding the user on what to do next.")

# --- 3. AI Content Generation Function (Single Call) ---
def generate_all_content(topic: str):
    print(f"Generating all page content for topic: '{topic}' in a single API call...")
    try:
        # The AI model
        chat = ChatDeepSeek(model="deepseek-chat")
        
        # The JSON parser
        parser = JsonOutputParser(pydantic_object=LandingPageContent)
        
        # The prompt template
        prompt = ChatPromptTemplate.from_template(
            "You are a professional copywriter. Generate all text content for a landing page about the given topic.\n"
            "{format_instructions}\n"
            "The topic is: {topic}\n"
            "Respond with ONLY the JSON object, without any introductory text."
        )
        
        # The generation chain
        chain = prompt | chat | parser
        
        # Invoke the chain to get the structured data
        result = chain.invoke({
            "topic": topic,
            "format_instructions": parser.get_format_instructions()
        })
        
        print("...generation complete.")
        return result
        
    except Exception as e:
        print(f"An error occurred during AI generation: {e}")
        # In case of failure, return a dictionary with error messages
        return {key: f"Error generating content for {key}" for key in LandingPageContent.__fields__.keys()}

# --- 4. Main Script Logic ---
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process.py <hero_layout_name.png>")
        sys.exit(1)

    hero_image_name = sys.argv[1]
    hero_layout_name = os.path.splitext(hero_image_name)[0]

    hero_template_path = f"hero_templates/{hero_layout_name}.html"
    base_template_path = "working_templates/base_template.html"
    mod_template_path = "working_templates/mod_template.jinja2"
    output_html_path = 'generated/index.html'

    # Combine base and hero templates
    print(f"Combining '{base_template_path}' with '{hero_template_path}'...")
    try:
        with open(base_template_path, 'r') as f_base, open(hero_template_path, 'r') as f_hero:
            base_content = f_base.read()
            hero_content = f_hero.read()
        final_template_content = base_content.replace("<!-- HERO_SECTION_PLACEHOLDER -->", hero_content)
        with open(mod_template_path, 'w') as f_mod:
            f_mod.write(final_template_content)
    except FileNotFoundError as e:
        print(f"ERROR: Template file not found: {e}. Make sure '{hero_layout_name}' is a valid layout.")
        sys.exit(1)

    # Load configuration
    print("Loading configuration from job_proposal.yaml...")
    with open('job_proposal.yaml', 'r') as f:
        config = yaml.safe_load(f)
    landing_topic = config.get('landing_topic', 'a generic business solution')
    
    # Generate all dynamic content with a single AI call
    generated_data = generate_all_content(landing_topic)

    # Combine all data for rendering
    template_data = {
        **config.get('theme', {}),
        **config.get('content', {}),
        **generated_data,
        'hero': config.get('theme', {}).get('hero', {})
    }
    
    # Render final HTML
    print("Rendering the Jinja2 template...")
    env = Environment(loader=FileSystemLoader('working_templates'))
    template = env.get_template(os.path.basename(mod_template_path))
    output_html = template.render(template_data)
    
    with open(output_html_path, 'w') as f:
        f.write(output_html)
    
    # Build Tailwind CSS
    print("Building Tailwind CSS styles...")
    os.system("npm run build-css")
        
    print(f"\nSuccessfully generated the landing page!")
    print(f"You can find it at: {output_html_path}")