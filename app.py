import streamlit as st
import asyncio
from utils.fetch_articles import process_articles_async, validate_urls
from utils.chat_logic import generate_response, suggest_relevant_url
import config

st.title("FineChat: News Research Tool 📈")
st.sidebar.title("News Article URLs")

st.sidebar.markdown("Enter News Article URLs below (one URL per line)")
urls_input = st.sidebar.text_area("Article URLs", placeholder="Enter URLs here")

urls = list(set(urls_input.strip().split("\n"))) if urls_input else []
valid_urls, invalid_urls = validate_urls(urls)

if invalid_urls:
    st.sidebar.error(f"Invalid URLs detected and ignored:\n{chr(10).join(invalid_urls)}")
urls = valid_urls

ARTICLE_LIMIT = 10
if len(urls) > ARTICLE_LIMIT:
    st.sidebar.warning(f"You have entered {len(urls)} URLs. Processing may take longer.")

process_url_clicked = st.sidebar.button("Process URLs")
main_placeholder = st.empty()

# Initialize session state
if 'article_data' not in st.session_state:
    st.session_state.article_data = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if process_url_clicked:
    if not urls:
        st.error("Please enter URLs in the sidebar to process.")
    else:
        main_placeholder.text("Loading and processing articles...")
        article_data_with_urls = asyncio.run(process_articles_async(urls))

        st.session_state.article_data = []
        error_messages = []

        for result, url in article_data_with_urls:
            if isinstance(result, str) and result.startswith("Error"):
                error_messages.append(f"{result} (URL: {url})")
            elif result:
                st.session_state.article_data.append((result, url))

        if st.session_state.article_data:
            st.write(f"Loaded {len(st.session_state.article_data)} articles.")
            st.session_state.chat_history.append({"role": "assistant", "content": "Articles processed. Ask me anything!"})
        else:
            st.error("No valid articles found after processing.")

        if error_messages:
            st.warning("Some articles could not be loaded:")
            for msg in error_messages:
                st.warning(msg)

# Display chat history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

query = st.chat_input("Ask a Question: ")
if query and st.session_state.article_data:
    st.session_state.chat_history.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.spinner("Generating answer..."):
        answer_text = generate_response(query, st.session_state.article_data)

    st.session_state.chat_history.append({"role": "assistant", "content": answer_text})
    with st.chat_message("assistant"):
        st.markdown(answer_text)

    suggested_url = suggest_relevant_url(query, st.session_state.article_data)
    if suggested_url:
        st.subheader("Suggested Source for More Information:")
        st.write(f"[Read more at]({suggested_url})")
    else:
        st.subheader("Sources:")
        for _, url in st.session_state.article_data:
            st.write(url)

elif query:
    st.error("No articles processed. Please enter URLs and click 'Process URLs' first.")
    st.session_state.chat_history.append({"role": "assistant", "content": "Please enter URLs and click 'Process URLs' first."})
    with st.chat_message("assistant"):
        st.markdown("Please enter URLs and click 'Process URLs' first.")
