import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from model_runner import run_analysis, check_analysis_cache, load_analysis_result

# Fallacy descriptions
fallacy_titles = {
    'Ad Hominem': "🗡️ The Personal Attacker",
    'Ad Populum': "👥 The Crowd Follower",
    'Appeal to Emotion': "💓 The Emotion Mover",
    'False Dilemma': "⚫⚪ The Black-and-White Thinker",
    'Faulty Generalization': "🧩 The Pattern Seeker",
    'False Causality': "🔗 The Cause Collector",
    'Appeal to Authority': "📢 The Expert Believer",
    'No Fallacy': "🧠 The Logic Thinker"
}

fallacy_descriptions = {
    'Ad Hominem': "You argue by attacking people, not ideas.",
    'Ad Populum': "You believe it's true because 'everyone else does.' Safety in numbers, right?",
    'Appeal to Emotion': "You trust your heart more than your head. If it made you feel something, that's all the proof you need.",
    'False Dilemma': "In your world, it's this or that. No middle ground. No nuance. Just pick a side.",
    'Faulty Generalization': "You see one example and suddenly there's a pattern. Your brain loves connecting dots—even imaginary ones.",
    'False Causality': "If two things happen close together, you connect the dots. Coincidence? Never.",
    'Appeal to Authority': "You don't always need facts—as long as someone important said it with confidence.",
    'No Fallacy': "You think before you post. Rare, reasonable, and surprisingly chill online."
}

# Detailed fallacy definitions and typical phrases for tweet selection
fallacy_details = {
    'Ad Hominem': {
        'definition': "Attacking the person making an argument rather than addressing the argument itself.",
        'typical_phrases': [
            '"People like you...", "Don\'t listen to him, he\'s just...", "You can\'t trust someone who..."'
        ]
    },
    'Ad Populum': {
        'definition': "Using majority opinion or popularity as the primary evidence for a claim.",
        'typical_phrases': [
            '"Everyone thinks...", "This is mainstream opinion", "Most people agree...", "Everybody knows..."'
        ]
    },
    'Appeal to Emotion': {
        'definition': "Persuading through emotional manipulation rather than logical reasoning.",
        'typical_phrases': [
            '"Think of the children", "This is terrifying", "How can you not care about...", "Don\'t you feel..."'
        ]
    },
    'False Dilemma': {
        'definition': "Presenting only two options when more possibilities exist.",
        'typical_phrases': [
            '"Either...or...", "You\'re either with us or against us", "There are only two choices", "It\'s all or nothing"'
        ]
    },
    'Faulty Generalization': {
        'definition': "Drawing broad conclusions from limited or insufficient evidence.",
        'typical_phrases': [
            '"All...are...", "Every time...", "People always...", "Never...", "Every single..."'
        ]
    },
    'False Causality': {
        'definition': "Incorrectly assuming causation, often mistaking correlation for cause-and-effect.",
        'typical_phrases': [
            '"Because of...", "This caused...", "As a result of...", "Led to...", "Made happen..."'
        ]
    },
    'Appeal to Authority': {
        'definition': "Accepting claims solely because an authority figure made them, regardless of relevance.",
        'typical_phrases': [
            '"Experts say...", "According to authorities...", "Studies show...", "Scientists claim...", "The experts agree..."'
        ]
    },
    'No Fallacy': {
        'definition': "Logical, well-reasoned arguments without identifiable fallacies.",
        'typical_phrases': [
            '"Based on evidence...", "Research indicates...", "Data suggests...", "According to peer-reviewed studies..."'
        ]
    }
}

# App title
st.set_page_config(page_title="Tweet Fallacy Analyzer", layout="wide")
st.title("🧠 Tweet Logical Fallacy Analyzer")

# Add custom CSS to minimize scroll jumping
st.markdown("""
<style>
html {
    scroll-behavior: smooth;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analyzed_data' not in st.session_state:
    st.session_state.analyzed_data = None
if 'selected_fallacy' not in st.session_state:
    st.session_state.selected_fallacy = None
if 'game_completed' not in st.session_state:
    st.session_state.game_completed = False
if 'game_tweets' not in st.session_state:
    st.session_state.game_tweets = []
if 'user_answers' not in st.session_state:
    st.session_state.user_answers = {}
if 'game_results' not in st.session_state:
    st.session_state.game_results = None
if 'show_game' not in st.session_state:
    st.session_state.show_game = False
if 'tweets_unlocked' not in st.session_state:
    st.session_state.tweets_unlocked = False

# Input form
with st.form("input_form"):
    username = st.text_input("Enter Twitter username:", "elonmusk")
    submitted = st.form_submit_button("Analyze")

if submitted:
    with st.spinner("Analyzing tweets..."):
        df = run_analysis(username)

    if df.empty:
        st.warning("No tweets found or failed to fetch.")
    else:
        st.session_state.analyzed_data = df
        st.session_state.selected_fallacy = None

# Display results if we have data
if st.session_state.analyzed_data is not None:
    df = st.session_state.analyzed_data
    
    # Check if dataframe is empty
    if df.empty:
        st.warning("No data to display.")
    else:
        # Count fallacies
        fallacy_counts = df["label_name"].value_counts()
        top_fallacy = fallacy_counts.idxmax()

        # Display logical portrait
        st.markdown("### 🎭 Your Logical Portrait")
        
        # Check if "No Fallacy" is the most common
        if top_fallacy == "No Fallacy":
            # Find the second most common fallacy (excluding "No Fallacy")
            fallacy_only_counts = fallacy_counts[fallacy_counts.index != 'No Fallacy']
            if len(fallacy_only_counts) > 0:
                second_fallacy = fallacy_only_counts.idxmax()
                second_fallacy_name = fallacy_titles[second_fallacy].split(" ", 1)[1]  # Remove emoji
                
                # Display mixed portrait
                st.markdown(f"""
                <div style="font-size: 1.2rem; margin-bottom: 0.5rem; line-height: 1.4;">
                    Most of the time you are the <span style="font-weight: bold; font-size: 1.5rem; color: #1f77b4;">Logic Thinker</span>, but your potential tendency is <span style="font-weight: bold; font-size: 1.5rem; color: #ff6b6b;">{second_fallacy_name}</span>.
                </div>
                """, unsafe_allow_html=True)
                
                # Display description of the second most common fallacy
                st.markdown(f'<div style="font-size: 1.2rem; line-height: 1.4; margin-bottom: 1.5rem;">{fallacy_descriptions[second_fallacy]}</div>', unsafe_allow_html=True)
            else:
                # Only "No Fallacy" found
                fallacy_name = fallacy_titles[top_fallacy].split(" ", 1)[1]  # Remove emoji
                st.markdown(f"""
                <div style="font-size: 1.2rem; margin-bottom: 0.5rem; line-height: 1.4;">
                    You are the <span style="font-weight: bold; font-size: 1.5rem; color: #1f77b4;">{fallacy_name}</span>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f'<div style="font-size: 1.2rem; line-height: 1.4; margin-bottom: 1.5rem;">{fallacy_descriptions[top_fallacy]}</div>', unsafe_allow_html=True)
        else:
            # Regular case: fallacy is the most common
            fallacy_name = fallacy_titles[top_fallacy].split(" ", 1)[1]  # Remove emoji
            
            # Display "You are the [Fallacy Name]" with fallacy name emphasized
            st.markdown(f"""
            <div style="font-size: 1.2rem; margin-bottom: 0.5rem; line-height: 1.4;">
                You are the <span style="font-weight: bold; font-size: 1.5rem; color: #1f77b4;">{fallacy_name}</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Display description
            st.markdown(f'<div style="font-size: 1.2rem; line-height: 1.4; margin-bottom: 1.5rem;">{fallacy_descriptions[top_fallacy]}</div>', unsafe_allow_html=True)

        # Create two columns for better layout
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("### 📊 Logical Fallacy Distribution")
            
            # Pie chart data
        pie_df = fallacy_counts.reset_index()
        pie_df.columns = ["Fallacy", "Count"]
        pie_df["Percentage"] = (pie_df["Count"] / pie_df["Count"].sum() * 100).round(2)

            # Create interactive pie chart
        fig = px.pie(
            pie_df,
            names="Fallacy",
            values="Count",
            hole=0.3,
            hover_data=["Percentage"],
        )
        fig.update_traces(
            textinfo="percent+label",
                hovertemplate="%{label}<br>Count: %{value}<br>Percentage: %{percent}<extra></extra>",
            pull=[0.05] * len(pie_df)
            )
            fig.update_layout(showlegend=True, height=400)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### 🕸️ Fallacy Radar Chart")
            
            # Create radar chart data (excluding 'No Fallacy')
            radar_fallacies = ['Ad Hominem', 'Ad Populum', 'Appeal to Emotion', 'False Dilemma', 
                             'Faulty Generalization', 'False Causality', 'Appeal to Authority']
            
            # Count occurrences for each fallacy and get corresponding titles
            radar_counts = []
            radar_labels = []
            for fallacy in radar_fallacies:
                count = len(df[df["label_name"] == fallacy])
                radar_counts.append(count)
                radar_labels.append(fallacy_titles[fallacy])
            
            # Create radar chart
            radar_fig = go.Figure()
            
            radar_fig.add_trace(go.Scatterpolar(
                r=radar_counts,
                theta=radar_labels,
                fill='toself',
                name='Fallacy Distribution',
                line=dict(color='#1f77b4'),
                fillcolor='rgba(31, 119, 180, 0.3)',
                hovertemplate='<b>%{customdata}</b><br>' +
                              'Count: %{r}<br>' +
                              '<extra></extra>',
                customdata=radar_fallacies
            ))
            
            radar_fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, max(radar_counts) * 1.1 if max(radar_counts) > 0 else 1]
                    )
                ),
                showlegend=False,
                height=400,
                margin=dict(t=40, b=40, l=40, r=40)
            )
            
            st.plotly_chart(radar_fig, use_container_width=True)

        # Fallacy selector section (full width)
        st.markdown("### 🔍 Select a Fallacy to View Tweets:")
        st.info("👇 Select a fallacy type to view specific tweets and details!")
        
        # Filter out 'No Fallacy' from fallacy options
        fallacy_options = [f for f in fallacy_counts.index if f != 'No Fallacy']
        
        # Create fallacy selector using radio buttons to avoid page jumping
        fallacy_labels = [f"{fallacy} ({fallacy_counts[fallacy]})" for fallacy in fallacy_options]
        fallacy_labels.insert(0, "None selected")
        
        selected_option = st.radio(
            "Choose a fallacy type:",
            options=fallacy_labels,
            index=0,
            horizontal=True,
            key="fallacy_selector"
        )
        
        # Update session state based on selection
        if selected_option == "None selected":
            selected_fallacy_name = None
        else:
            # Extract fallacy name from the label
            selected_fallacy_name = None
            for fallacy in fallacy_options:
                if selected_option.startswith(fallacy):
                    selected_fallacy_name = fallacy
                    break

        # Show selected fallacy details (full width)
        if selected_fallacy_name:
            selected_tweets = df[df["label_name"] == selected_fallacy_name]
            selected_fallacy = selected_fallacy_name
            
            st.markdown(f"### 📚 {selected_fallacy} Analysis")
            
            # Show detailed definition and typical phrases
            if selected_fallacy in fallacy_details:
                fallacy_info = fallacy_details[selected_fallacy]
                
                # Definition section
                st.markdown("#### 💡 Definition")
                st.write(fallacy_info['definition'])
                
                # Typical phrases section
                st.markdown("#### 🔍 How to Identify")
                for phrase in fallacy_info['typical_phrases']:
                    st.markdown(f"• {phrase}")
                
                st.markdown("---")
            
            # Game and View Tweets buttons
            col1, col2 = st.columns(2)
            
            with col1:
                game_button = st.button("🎮 Fallacy Judgment Game", type="primary", use_container_width=True)
            
            with col2:
                if st.session_state.tweets_unlocked:
                    view_tweets_button = st.button("📖 View Tweets", use_container_width=True)
                else:
                    view_tweets_button = st.button("📖 View Tweets", disabled=True, help="Complete the game to unlock", use_container_width=True)
            
            # Handle button clicks
            if game_button:
                # Get all fallacy tweets for the game (not just selected fallacy)
                fallacy_tweets = df[df["label_name"] != "No Fallacy"]
                
                if len(fallacy_tweets) < 5:
                    n = len(fallacy_tweets)
                else:
                    n = 5
                
                if n > 0:
                    # Sample tweets randomly
                    st.session_state.game_tweets = fallacy_tweets.sample(n=n).to_dict('records')
                    st.session_state.show_game = True
                    st.session_state.user_answers = {}
                    st.session_state.game_results = None
                    st.rerun()
                else:
                    st.warning("No fallacy tweets found for the game!")
            
            # Show game interface
            if st.session_state.show_game and st.session_state.game_tweets:
                st.markdown("---")
                st.markdown("### 🎯 Fallacy Judgment Game")
                st.markdown("**Instructions:** Select the correct fallacy type for each tweet below.")
                
                # All possible fallacy options for the game
                all_fallacies = ['Ad Hominem', 'Ad Populum', 'Appeal to Emotion', 'False Dilemma', 
                               'Faulty Generalization', 'False Causality', 'Appeal to Authority', 'No Fallacy']
                
                with st.form("game_form"):
                    for i, tweet in enumerate(st.session_state.game_tweets):
                        # Show result if game has been submitted
                        if st.session_state.game_results:
                            user_answer = st.session_state.user_answers.get(i, "No Fallacy")
                            correct_answer = tweet['label_name']
                            
                            if user_answer == correct_answer:
                                st.markdown(f"**Tweet {i+1}:** ✅ **Correct**")
                            else:
                                st.markdown(f"**Tweet {i+1}:** ❌ **Incorrect** Your answer: {user_answer} | Correct answer: {correct_answer}")
                        else:
                            st.markdown(f"**Tweet {i+1}:**")
                        
                        st.markdown(f"> {tweet['content']}")
                        
                        # Only show dropdown if game hasn't been submitted yet
                        if not st.session_state.game_results:
                            # Dropdown for answer selection
                            answer = st.selectbox(
                                f"Select fallacy type for Tweet {i+1}:",
                                options=all_fallacies,
                                key=f"answer_{i}",
                                index=0
                            )
                            st.session_state.user_answers[i] = answer
                        
                        st.markdown("")
                    
                    # Submit button
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        submit_game = st.form_submit_button("🎊 Submit Answers", type="primary")
                    with col2:
                        if st.session_state.game_results is not None:
                            replay_game = st.form_submit_button("🔄 Play Again")
                
                # Handle game submission
                if submit_game:
                    correct_count = 0
                    total_count = len(st.session_state.game_tweets)
                    
                    for i, tweet in enumerate(st.session_state.game_tweets):
                        user_answer = st.session_state.user_answers.get(i, "No Fallacy")
                        correct_answer = tweet['label_name']
                        if user_answer == correct_answer:
                            correct_count += 1
                    
                    accuracy = (correct_count / total_count) * 100
                    st.session_state.game_results = {
                        'correct': correct_count,
                        'total': total_count,
                        'accuracy': accuracy
                    }
                    st.session_state.tweets_unlocked = True
                    st.rerun()
                
                # Handle replay
                if 'replay_game' in locals() and replay_game:
                    # Get all fallacy tweets for the game again
                    fallacy_tweets = df[df["label_name"] != "No Fallacy"]
                    
                    if len(fallacy_tweets) < 5:
                        n = len(fallacy_tweets)
                    else:
                        n = 5
                    
                    if n > 0:
                        st.session_state.game_tweets = fallacy_tweets.sample(n=n).to_dict('records')
                        st.session_state.user_answers = {}
                        st.session_state.game_results = None
                        st.rerun()
                
                # Show game results summary
                if st.session_state.game_results:
                    st.markdown("---")
                    results = st.session_state.game_results
                    st.success(f"**🎯 Your Score: {results['correct']}/{results['total']} ({results['accuracy']:.1f}%)**")
            
            # Show tweets section (only when unlocked and button clicked)
            if st.session_state.tweets_unlocked and 'view_tweets_button' in locals() and view_tweets_button:
                st.markdown("---")
                st.markdown(f"### 🐦 {selected_fallacy} Tweets ({len(selected_tweets)} found)")
                
                # Display tweets in an expander for better organization
                for i, (_, tweet) in enumerate(selected_tweets.iterrows(), 1):
                    with st.expander(f"Tweet {i}", expanded=(i <= 3)):  # First 3 tweets expanded
                        st.write(tweet["content"])
        else:
            # Show hint when no fallacy is selected
            st.markdown("### 📝 No Fallacy Selected")
            st.markdown("Select a fallacy type above to view specific tweets and play the judgment game.")
            
            # Reset game state when no fallacy is selected
            st.session_state.show_game = False
            st.session_state.tweets_unlocked = False

        # Additional statistics
        st.markdown("---")
        st.markdown("### 📈 Quick Stats")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Tweets", len(df))
        with col2:
            # Find most common fallacy excluding 'No Fallacy'
            fallacy_only_counts = fallacy_counts[fallacy_counts.index != 'No Fallacy']
            if len(fallacy_only_counts) > 0:
                most_common_fallacy = fallacy_only_counts.idxmax()
            else:
                most_common_fallacy = "None found"
            st.metric("Most Common Fallacy", most_common_fallacy)
        with col3:
            fallacy_rate = round(len(df[df["label_name"] != "No Fallacy"]) / len(df) * 100, 1)
            st.metric("Fallacy Rate", f"{fallacy_rate}%")
        with col4:
            # Count unique fallacies excluding 'No Fallacy'
            unique_fallacies = len([f for f in df["label_name"].unique() if f != 'No Fallacy'])
            st.metric("Fallacy Types Found", unique_fallacies)