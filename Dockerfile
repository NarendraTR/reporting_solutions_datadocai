FROM public.ecr.aws/docker/library/python:3.9.15

# Update and install dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    software-properties-common \
    curl
    # libgomp1 
    # libgomp1 for lightgbm

# Create user and usergroup
RUN groupadd -g 1234 deploymentgroup && \
    useradd -m -u 1234 -g deploymentgroup deployment

# Create writable directory for Streamlit config
RUN mkdir -p /tmp/.streamlit && \
    chown -R deployment:deploymentgroup /tmp/.streamlit

USER deployment
ENV PATH="/home/deployment/.local/bin:$PATH"

# Set Streamlit environment variables to use writable directory
ENV STREAMLIT_CONFIG_PATH=/tmp/.streamlit
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
ENV STREAMLIT_SERVER_FILE_WATCHER_TYPE=none

# Set the working directory to /app
WORKDIR /workspace

RUN pip install --upgrade pip
RUN pip install numpy==1.26.4
COPY requirements.txt ./requirements.txt
RUN pip install -r requirements.txt
RUN pip install pypandoc[all]
 
# Make port 8501 available to the world outside this container
EXPOSE 8501

# COPY the files in the container 
COPY tr_hrz_logo_rgb_color.png ./tr_hrz_logo_rgb_color.png
COPY app.py ./app.py
COPY Claude_app.py ./Claude_app.py
COPY gtp_claude_app.py ./gtp_claude_app.py
COPY RS Data for Report Bridge.xlsx ./RS Data for Report Bridge.xlsx
COPY RS_Data Documentation Framework.xlsx ./RS_Data Documentation Framework.xlsx
 
# Run app.py when the container launches
# CMD ["streamlit", "run", "/workspace/app.py", "--browser.gatherUsageStats", "False", "--server.port", "8501", "--theme.base=light"]
CMD ["streamlit", "run", "/workspace/app.py", "--server.port", "8501", "--theme.base=light", "--server.fileWatcherType", "none", "--browser.gatherUsageStats", "false"]