import streamlit as st


def footer_home():
    logo_url = f"data:image/png;base64,{__import__('base64').b64encode(open(__import__('pathlib').Path(__file__).resolve().parents[2] / 'assets' / 'college_logo.png', 'rb').read()).decode()}"

    st.markdown(f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; items-align:center">
        <p style="font-weight:bold; color:white; font-size:20px;"> Created with ❤️ by </p>  
        <img src='{logo_url}' style='height:100px; max-height:100px; width:auto; max-width:100%' />
        </div>
                
                """, unsafe_allow_html=True)


def footer_dashboard():
    logo_url = f"data:image/png;base64,{__import__('base64').b64encode(open(__import__('pathlib').Path(__file__).resolve().parents[2] / 'assets' / 'college_logo.png', 'rb').read()).decode()}"
    
    st.markdown(f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; items-align:center">
        <p style="font-weight:bold; color:black; font-size:20px;"> Created with ❤️ by </p>  
        <img src='{logo_url}' style='height:100px; max-height:100px; width:auto; max-width:100%' />
        </div>
                
                """, unsafe_allow_html=True)
