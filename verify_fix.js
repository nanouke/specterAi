// Simple script to verify the frontend fix is working
// Run this in the browser console to check localStorage settings

console.log("🔍 Checking Spec-Bot Settings...");

// Check if settings exist in localStorage
const settings = localStorage.getItem('specbot_settings');
if (settings) {
    const parsed = JSON.parse(settings);
    console.log("✅ Settings found in localStorage:");
    console.log("   Provider:", parsed.llm_provider);
    console.log("   Model:", parsed.model_name);
    console.log("   Full settings:", parsed);
    
    if (parsed.llm_provider === 'lmstudio') {
        console.log("✅ LM Studio is configured as the provider!");
    } else {
        console.log("❌ LM Studio is NOT configured as the provider!");
        console.log("   Current provider:", parsed.llm_provider);
    }
} else {
    console.log("❌ No settings found in localStorage!");
    console.log("   Please go to Settings and configure LM Studio as the provider.");
}

// Check if the fix is loaded
console.log("\n🔍 Checking if the fix is loaded...");
console.log("   Look for the function 'getCurrentLLMProvider' in the ChatInterface component.");
console.log("   If you see this function when you type in the chat, the fix is loaded.");

console.log("\n📋 Next steps:");
console.log("1. Make sure LM Studio is selected in Settings");
console.log("2. Save the settings");
console.log("3. Try typing 'create me a todo app' in the chat");
console.log("4. Check the console for: 'Starting workflow with provider: lmstudio'"); 