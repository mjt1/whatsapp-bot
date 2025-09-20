# Working Streamlit WhatsApp Chatbot - Simple Version
# Save as app.py

import streamlit as st
import pandas as pd
import numpy as np
import random
import json
from datetime import datetime
import plotly.express as px

# ===== CONFIGURATION =====
st.set_page_config(
    page_title="WhatsApp Service Bot",
    page_icon="🤖",
    layout="wide"
)

# ===== SERVICE DATA =====
@st.cache_data
def load_service_data():
    return {
        'plumbing': [
            {"name": "John Plumbing Services", "rating": 4.8, "price": 2500, "phone": "+254712345678", 
             "location": "Westlands", "available": True, "distance_km": 2.5},
            {"name": "Quick Fix Plumbers", "rating": 4.5, "price": 2200, "phone": "+254723456789", 
             "location": "Kilimani", "available": True, "distance_km": 3.2},
            {"name": "Express Plumbing", "rating": 4.6, "price": 2400, "phone": "+254745678901", 
             "location": "CBD", "available": True, "distance_km": 1.8}
        ],
        'electrical': [
            {"name": "Spark Electrical", "rating": 4.9, "price": 3000, "phone": "+254756789012", 
             "location": "Parklands", "available": True, "distance_km": 4.1},
            {"name": "Power Solutions", "rating": 4.4, "price": 2800, "phone": "+254767890123", 
             "location": "Eastlands", "available": True, "distance_km": 5.3}
        ],
        'cleaning': [
            {"name": "Sparkle Cleaning", "rating": 4.7, "price": 1500, "phone": "+254789012345", 
             "location": "Nairobi", "available": True, "distance_km": 3.0},
            {"name": "Deep Clean Services", "rating": 4.5, "price": 1800, "phone": "+254790123456", 
             "location": "Kileleshwa", "available": True, "distance_km": 2.8}
        ],
        'beauty_salon': [
            {"name": "Glamour Beauty Salon", "rating": 4.6, "price": 800, "phone": "+254712345670", 
             "location": "Westlands", "available": True, "distance_km": 2.5},
            {"name": "Elegant Spa", "rating": 4.8, "price": 1200, "phone": "+254723456781", 
             "location": "Kilimani", "available": True, "distance_km": 3.2}
        ],
        'software_dev': [
            {"name": "TechCraft Solutions", "rating": 4.9, "price": 50000, "phone": "+254745678903", 
             "location": "Karen", "available": True, "distance_km": 8.5},
            {"name": "CodeMasters", "rating": 4.7, "price": 40000, "phone": "+254756789014", 
             "location": "Westlands", "available": True, "distance_km": 2.5}
        ],
        'graphics_design': [
            {"name": "Creative Studio", "rating": 4.8, "price": 5000, "phone": "+254778901236", 
             "location": "Parklands", "available": True, "distance_km": 4.1},
            {"name": "Design Hub", "rating": 4.6, "price": 4500, "phone": "+254789012347", 
             "location": "CBD", "available": True, "distance_km": 1.8}
        ]
    }

# ===== SIMPLE CHATBOT CLASS =====
class SimpleServiceBot:
    def __init__(self):
        self.service_data = load_service_data()
        
        # Simple keyword mapping
        self.service_keywords = {
            'plumbing': ['plumber', 'plumbing', 'pipe', 'water', 'leak', 'drain', 'toilet', 'faucet'],
            'electrical': ['electrician', 'electrical', 'power', 'wiring', 'lights', 'socket'],
            'cleaning': ['cleaning', 'cleaner', 'clean', 'sanitize', 'house cleaning', 'office cleaning'],
            'beauty_salon': ['salon', 'beauty', 'hair', 'haircut', 'manicure', 'pedicure', 'massage'],
            'software_dev': ['software', 'developer', 'programming', 'app', 'website', 'coding'],
            'graphics_design': ['graphics', 'design', 'logo', 'poster', 'branding', 'creative']
        }
        
        self.greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'jambo']
    
    def detect_service(self, message):
        """Simple keyword-based service detection"""
        message_lower = message.lower()
        
        # Check for greetings
        if any(greeting in message_lower for greeting in self.greetings):
            return 'greeting'
        
        # Check for service keywords
        for service, keywords in self.service_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                return service
        
        return 'unknown'
    
    def get_providers(self, service_type, location=None):
        """Get providers for a service"""
        if service_type not in self.service_data:
            return []
        
        providers = self.service_data[service_type]
        available_providers = [p for p in providers if p['available']]
        
        # Sort by distance then rating
        available_providers.sort(key=lambda x: (x['distance_km'], -x['rating']))
        return available_providers[:3]
    
    def format_providers_response(self, providers, service_type, location=None):
        """Format provider response"""
        if not providers:
            return f"Sorry, no {service_type.replace('_', ' ')} providers are available right now."
        
        location_text = f" near {location}" if location else ""
        response = f"Found {len(providers)} {service_type.replace('_', ' ')} providers{location_text}:\n\n"
        
        for i, provider in enumerate(providers, 1):
            response += f"**{i}. {provider['name']}** ⭐ {provider['rating']}/5\n"
            response += f"💰 KES {provider['price']:,}\n"
            response += f"📍 {provider['location']} ({provider['distance_km']}km away)\n"
            response += f"📱 {provider['phone']}\n\n"
        
        response += "Reply with the number (1, 2, 3) to book!"
        return response
    
    def process_message(self, message, location=None):
        """Process user message and return response with conversation flow"""
        message_clean = message.strip()
        
        # Check if user is selecting a provider (1, 2, 3)
        if message_clean in ['1', '2', '3'] and hasattr(st.session_state, 'last_providers'):
            return self.handle_provider_selection(message_clean, st.session_state.last_providers, st.session_state.last_service)
        
        # Check if user is selecting payment method
        if message_clean in ['1', '2', '3'] and hasattr(st.session_state, 'selected_provider'):
            return self.handle_payment_selection(message_clean, st.session_state.selected_provider)
        
        # Regular service detection
        service_type = self.detect_service(message)
        
        if service_type == 'greeting':
            return "Hello! 👋 I'm your local services assistant. What service do you need today?\n\nI can help you find:\n🔧 Plumbers\n⚡ Electricians\n🧹 Cleaning services\n💄 Beauty salons\n💻 Software developers\n🎨 Graphics designers"
        
        elif service_type == 'unknown':
            return "I can help you find local services! Try asking for:\n\n🔧 'I need a plumber'\n⚡ 'Looking for electrician'\n🧹 'Need cleaning service'\n💄 'Find beauty salon'\n💻 'Need software developer'\n🎨 'Looking for graphic designer'"
        
        else:
            providers = self.get_providers(service_type, location)
            response = self.format_providers_response(providers, service_type, location)
            
            # Store providers for booking flow
            st.session_state.last_providers = providers
            st.session_state.last_service = service_type
            
            return response
    
    def handle_provider_selection(self, choice, providers, service_type):
        """Handle when user selects a provider (1, 2, 3)"""
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(providers):
                selected_provider = providers[choice_idx]
                
                # Generate booking ID
                booking_id = f"BK{random.randint(1000, 9999)}"
                
                # Store selected provider for payment flow
                st.session_state.selected_provider = selected_provider
                st.session_state.booking_id = booking_id
                
                response = f"Great choice! 🎉\n\n"
                response += f"**{selected_provider['name']}** has been selected\n"
                response += f"📋 Booking ID: {booking_id}\n"
                response += f"💰 Estimated Cost: KES {selected_provider['price']:,}\n"
                response += f"📍 Location: {selected_provider['location']}\n"
                response += f"📱 Contact: {selected_provider['phone']}\n"
                response += f"🚗 Distance: {selected_provider['distance_km']}km away\n\n"
                response += "How would you like to pay?\n\n"
                response += "1️⃣ M-Pesa 📱\n"
                response += "2️⃣ Cash on service 💵\n"
                response += "3️⃣ Bank Transfer 🏦\n\n"
                response += "Reply with 1, 2, or 3 to confirm payment method."
                
                return response
            else:
                return "Invalid selection. Please choose 1, 2, or 3."
        except (ValueError, IndexError):
            return "Please select a valid option (1, 2, or 3)."
    
    def handle_payment_selection(self, choice, provider):
        """Handle payment method selection"""
        payment_methods = {
            '1': 'M-Pesa 📱',
            '2': 'Cash on service 💵', 
            '3': 'Bank Transfer 🏦'
        }
        
        if choice in payment_methods:
            payment_method = payment_methods[choice]
            booking_id = st.session_state.booking_id
            
            response = f"Perfect! ✅\n\n"
            response += f"**🎉 Booking Confirmed**\n"
            response += f"📋 Booking ID: {booking_id}\n"
            response += f"🏢 Provider: {provider['name']}\n"
            response += f"💳 Payment: {payment_method}\n"
            response += f"📞 Contact: {provider['phone']}\n"
            response += f"📍 Location: {provider['location']}\n\n"
            
            if choice == '1':  # M-Pesa
                response += f"💰 **M-Pesa Payment Instructions:**\n"
                response += f"1. Go to M-Pesa menu on your phone\n"
                response += f"2. Select 'Paybill'\n"
                response += f"3. Business Number: 400200\n"
                response += f"4. Account Number: {booking_id}\n"
                response += f"5. Amount: KES {provider['price']:,}\n"
                response += f"6. Enter your M-Pesa PIN\n\n"
                response += f"📱 You'll receive a confirmation SMS shortly.\n\n"
            elif choice == '2':  # Cash
                response += f"💵 **Cash Payment:**\n"
                response += f"Pay KES {provider['price']:,} directly to the service provider when they arrive.\n\n"
            else:  # Bank Transfer
                response += f"🏦 **Bank Transfer Details:**\n"
                response += f"Account Name: {provider['name']}\n"
                response += f"Account Number: 1234567890\n"
                response += f"Bank: Equity Bank\n"
                response += f"Reference: {booking_id}\n"
                response += f"Amount: KES {provider['price']:,}\n\n"
            
            response += f"🕒 **Next Steps:**\n"
            response += f"• Expected arrival: 30-45 minutes\n"
            response += f"• You'll receive SMS updates\n"
            response += f"• Provider will call you directly\n\n"
            response += f"Need anything else? Just type your request! 😊"
            
            # Clear booking state
            if hasattr(st.session_state, 'selected_provider'):
                delattr(st.session_state, 'selected_provider')
            if hasattr(st.session_state, 'booking_id'):
                delattr(st.session_state, 'booking_id')
            if hasattr(st.session_state, 'last_providers'):
                delattr(st.session_state, 'last_providers')
            if hasattr(st.session_state, 'last_service'):
                delattr(st.session_state, 'last_service')
            
            return response
        else:
            return "Invalid payment option. Please choose:\n1️⃣ M-Pesa\n2️⃣ Cash on service\n3️⃣ Bank Transfer"

# ===== MAIN APP =====
def main():
    # Initialize session state
    if 'bot' not in st.session_state:
        st.session_state.bot = SimpleServiceBot()
    
    if 'messages' not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! 👋 I'm your local services assistant. What service do you need today?"}
        ]
    
    # Header
    st.title("💬 WhatsApp Business Chatbot")
    st.markdown("**Local Services Finder** - Find top-rated service providers in Nairobi!")
    
    # Sidebar
    with st.sidebar:
        st.header("🤖 Service Bot")
        st.markdown("---")
        
        # Location selector
        location = st.selectbox(
            "📍 Your Location",
            ["", "CBD", "Westlands", "Kilimani", "Karen", "Parklands", "Eastlands", "Lavington"],
            help="Select your location for better results"
        )
        
        st.markdown("---")
        st.markdown("### 🏪 Available Services")
        services = [
            "🔧 Plumbing",
            "⚡ Electrical", 
            "🧹 Cleaning",
            "💄 Beauty Salon",
            "💻 Software Development",
            "🎨 Graphics Design"
        ]
        
        for service in services:
            st.markdown(f"• {service}")
        
        st.markdown("---")
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = [
                {"role": "assistant", "content": "Hello! 👋 I'm your local services assistant. What service do you need today?"}
            ]
            st.rerun()
    
    # Chat interface
    st.markdown("---")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message... (e.g., 'I need a plumber')"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get bot response
        with st.chat_message("assistant"):
            with st.spinner("Finding services..."):
                response = st.session_state.bot.process_message(prompt, location)
                st.markdown(response)
        
        # Add bot response to messages
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        st.rerun()
    
    # Quick action buttons
    st.markdown("---")
    st.markdown("### ⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔧 Find Plumber", use_container_width=True):
            response = st.session_state.bot.process_message("I need a plumber", location)
            st.session_state.messages.extend([
                {"role": "user", "content": "I need a plumber"},
                {"role": "assistant", "content": response}
            ])
            st.rerun()
    
    with col2:
        if st.button("⚡ Find Electrician", use_container_width=True):
            response = st.session_state.bot.process_message("I need an electrician", location)
            st.session_state.messages.extend([
                {"role": "user", "content": "I need an electrician"},
                {"role": "assistant", "content": response}
            ])
            st.rerun()
    
    with col3:
        if st.button("🧹 Find Cleaner", use_container_width=True):
            response = st.session_state.bot.process_message("I need cleaning service", location)
            st.session_state.messages.extend([
                {"role": "user", "content": "I need cleaning service"},
                {"role": "assistant", "content": response}
            ])
            st.rerun()
    
    with col4:
        if st.button("💄 Find Salon", use_container_width=True):
            response = st.session_state.bot.process_message("I need a beauty salon", location)
            st.session_state.messages.extend([
                {"role": "user", "content": "I need a beauty salon"},
                {"role": "assistant", "content": response}
            ])
            st.rerun()
    
    # Analytics section
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Available Services", "6")
    
    with col2:
        total_providers = sum(len(providers) for providers in load_service_data().values())
        st.metric("Total Providers", total_providers)
    
    with col3:
        st.metric("Chat Messages", len(st.session_state.messages))
    
    # Service distribution chart
    if st.checkbox("📈 Show Service Analytics"):
        service_data = load_service_data()
        service_counts = {service.replace('_', ' ').title(): len(providers) 
                         for service, providers in service_data.items()}
        
        fig = px.bar(
            x=list(service_counts.keys()),
            y=list(service_counts.values()),
            title="Available Providers by Service Type",
            labels={'x': 'Service Type', 'y': 'Number of Providers'}
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Footer
    st.markdown("---")
    st.markdown("**🤖 WhatsApp Service Bot** - Connecting you with top local service providers!")

# Run the app
if __name__ == "__main__":
    main()