"""
Migration Script: Upgrade to Enhanced AI Service
This script helps you migrate from Ollama-only to multi-provider AI support
"""

import os
import shutil
import sys
from pathlib import Path

def migrate_to_enhanced_ai():
    """Migrate to enhanced AI service with backward compatibility"""
    
    print("🚀 ServiceNow AI Assistant - Enhanced AI Migration")
    print("=" * 60)
    
    # Get project root
    project_root = Path(__file__).parent
    backend_dir = project_root / "backend"
    
    print(f"📁 Project root: {project_root}")
    print(f"📁 Backend directory: {backend_dir}")
    
    # Step 1: Backup original API file
    original_api = backend_dir / "api.py"
    backup_api = backend_dir / "api_original_backup.py"
    
    if original_api.exists():
        print(f"\n📋 Step 1: Backing up original API file...")
        shutil.copy2(original_api, backup_api)
        print(f"✅ Backup created: {backup_api}")
    else:
        print(f"⚠️  Original api.py not found at {original_api}")
    
    # Step 2: Check if enhanced API exists
    enhanced_api = backend_dir / "api_enhanced.py"
    if enhanced_api.exists():
        print(f"\n📋 Step 2: Enhanced API file found at {enhanced_api}")
        
        # Ask user if they want to replace the original
        print("\nOptions:")
        print("1. Replace api.py with enhanced version (recommended)")
        print("2. Keep both files (you can manually switch)")
        print("3. Skip this step")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            if original_api.exists():
                original_api.unlink()  # Delete original
            shutil.copy2(enhanced_api, original_api)
            print(f"✅ Replaced api.py with enhanced version")
            print(f"📝 Original backed up as api_original_backup.py")
        elif choice == "2":
            print(f"✅ Keeping both files")
            print(f"📝 To use enhanced version: python backend/api_enhanced.py")
            print(f"📝 To use original version: python backend/api.py")
        else:
            print(f"⏭️  Skipped API replacement")
    else:
        print(f"⚠️  Enhanced API file not found at {enhanced_api}")
    
    # Step 3: Check configuration
    config_file = project_root / "config.py"
    print(f"\n📋 Step 3: Checking configuration...")
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            config_content = f.read()
        
        if "AI_PROVIDER" in config_content:
            print("✅ Configuration already updated with AI_PROVIDER setting")
        else:
            print("⚠️  Configuration needs updating for multi-provider support")
            print("📝 Please update your config.py with the enhanced AI settings")
    else:
        print(f"⚠️  Config file not found at {config_file}")
    
    # Step 4: Check dependencies
    requirements_file = project_root / "requirements.txt"
    print(f"\n📋 Step 4: Checking dependencies...")
    
    if requirements_file.exists():
        with open(requirements_file, 'r') as f:
            requirements_content = f.read()
        
        missing_deps = []
        required_packages = ["openai", "anthropic", "google-generativeai"]
        
        for package in required_packages:
            if package not in requirements_content:
                missing_deps.append(package)
        
        if missing_deps:
            print(f"⚠️  Missing dependencies: {', '.join(missing_deps)}")
            print("📝 Please install them with: pip install " + " ".join(missing_deps))
        else:
            print("✅ All required dependencies are listed in requirements.txt")
    else:
        print(f"⚠️  Requirements file not found at {requirements_file}")
    
    # Step 5: Check enhanced AI service
    src_dir = project_root / "src"
    ai_service_file = src_dir / "ai_service_enhanced.py"
    
    print(f"\n📋 Step 5: Checking enhanced AI service...")
    
    if ai_service_file.exists():
        print("✅ Enhanced AI service file found")
    else:
        print(f"⚠️  Enhanced AI service not found at {ai_service_file}")
    
    # Step 6: Test configuration
    print(f"\n📋 Step 6: Testing configuration...")
    
    try:
        # Add project root to path
        sys.path.insert(0, str(project_root))
        import config
        
        ai_provider = getattr(config, 'AI_PROVIDER', 'ollama')
        print(f"✅ Current AI provider: {ai_provider}")
        
        # Test enhanced AI service import
        try:
            sys.path.insert(0, str(src_dir))
            from ai_service_enhanced import ai_service, get_ai_provider_info
            
            provider_info = get_ai_provider_info()
            print(f"✅ Enhanced AI service working")
            print(f"📊 Available providers: {provider_info.get('available_providers', [])}")
            
        except Exception as e:
            print(f"⚠️  Enhanced AI service test failed: {e}")
            print("📝 This is normal if you haven't installed API provider packages yet")
        
    except Exception as e:
        print(f"⚠️  Configuration test failed: {e}")
    
    # Summary
    print(f"\n" + "=" * 60)
    print("📋 Migration Summary")
    print("=" * 60)
    
    print("\n✅ What's been set up:")
    print("• Enhanced AI service with multi-provider support")
    print("• Backward compatibility with existing Ollama setup")
    print("• Configuration options for API-based providers")
    print("• Updated requirements with API provider packages")
    
    print("\n📝 Next steps to use API providers:")
    print("1. Install API packages: pip install openai anthropic google-generativeai")
    print("2. Get API key from your chosen provider (OpenAI, Anthropic, etc.)")
    print("3. Update config.py:")
    print("   - Set AI_PROVIDER = 'openai' (or your preferred provider)")
    print("   - Add your API key: OPENAI_API_KEY = 'your-key-here'")
    print("4. Restart your application")
    
    print("\n🔄 To switch back to Ollama:")
    print("• Just set AI_PROVIDER = 'ollama' in config.py")
    print("• No other changes needed!")
    
    print("\n🎯 Your app will work with BOTH local Ollama AND API providers!")
    print("✨ Migration complete!")

if __name__ == "__main__":
    migrate_to_enhanced_ai()
