
#!/bin/bash

# Initialization script for Financial Text Analysis System

echo "Initializing Financial Text Analysis System..."

# Create necessary directories
mkdir -p output
mkdir -p uploads
mkdir -p templates

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
  echo "Creating .env file from template..."
  cp .env.example .env
  echo "Please edit .env file to configure your LLM access."
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create templates directory and index.html if they don't exist
mkdir -p templates
if [ ! -f templates/index.html ]; then
  echo "Creating index.html template..."
  cat > templates/index.html << 'EOL'
<!DOCTYPE html>
<html>
<head>
    <title>Financial Text Analysis System</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; line-height: 1.6; }
        h1 { color: #2c3e50; }
        .container { max-width: 800px; margin: 0 auto; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        textarea { width: 100%; height: 200px; padding: 8px; box-sizing: border-box; }
        select { padding: 8px; width: 100%; }
        button { background-color: #3498db; color: white; border: none; padding: 10px 15px; cursor: pointer; }
        button:hover { background-color: #2980b9; }
        .results { margin-top: 20px; padding: 15px; background-color: #f8f9fa; border-radius: 5px; }
        .error { color: red; }
        .tabs { display: flex; margin-bottom: 20px; }
        .tab { padding: 10px 15px; cursor: pointer; background-color: #f8f9fa; margin-right: 5px; }
        .tab.active { background-color: #3498db; color: white; }
        .tab-content { display: none; }
        .tab-content.active { display: block; }
        .file-upload { margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Financial Text Analysis System</h1>
        
        <div class="tabs">
            <div class="tab active" data-tab="text-tab">Text Analysis</div>
            <div class="tab" data-tab="file-tab">File Analysis</div>
        </div>
        
        <div id="text-tab" class="tab-content active">
            <div class="form-group">
                <label for="analysis-type">Analysis Type:</label>
                <select id="analysis-type">
                    <option value="comprehensive">Comprehensive Analysis</option>
                    <option value="sentiment">Sentiment Analysis</option>
                    <option value="clarity">Clarity Assessment</option>
                    <option value="temporality">Temporality Analysis</option>
                    <option value="topics">Topic Extraction</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="text-input">Enter Financial Text:</label>
                <textarea id="text-input" placeholder="Paste financial text here..."></textarea>
            </div>
            
            <button id="analyze-btn">Analyze Text</button>
            
            <div id="text-results" class="results" style="display: none;">
                <h2>Analysis Results</h2>
                <pre id="text-results-content"></pre>
            </div>
        </div>
        
        <div id="file-tab" class="tab-content">
            <div class="file-upload">
                <label for="file-input">Select File:</label>
                <input type="file" id="file-input">
            </div>
            
            <div class="form-group">
                <label>Analysis Types:</label>
                <div>
                    <input type="checkbox" id="sentiment-check" checked>
                    <label for="sentiment-check">Sentiment</label>
                </div>
                <div>
                    <input type="checkbox" id="clarity-check" checked>
                    <label for="clarity-check">Clarity</label>
                </div>
                <div>
                    <input type="checkbox" id="temporality-check" checked>
                    <label for="temporality-check">Temporality</label>
                </div>
                <div>
                    <input type="checkbox" id="topics-check" checked>
                    <label for="topics-check">Topics</label>
                </div>
            </div>
            
            <div class="form-group">
                <div>
                    <input type="checkbox" id="charts-check" checked>
                    <label for="charts-check">Generate Charts</label>
                </div>
                <div>
                    <input type="checkbox" id="report-check" checked>
                    <label for="report-check">Generate Report</label>
                </div>
            </div>
            
            <button id="analyze-file-btn">Analyze File</button>
            
            <div id="file-results" class="results" style="display: none;">
                <h2>File Analysis Results</h2>
                <div id="file-results-content"></div>
            </div>
        </div>
    </div>
    
    <script>
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                
                tab.classList.add('active');
                document.getElementById(tab.dataset.tab).classList.add('active');
            });
        });
        
        // Text analysis
        document.getElementById('analyze-btn').addEventListener('click', async () => {
            const text = document.getElementById('text-input').value;
            const analysisType = document.getElementById('analysis-type').value;
            
            if (!text) {
                alert('Please enter some text to analyze');
                return;
            }
            
            document.getElementById('analyze-btn').disabled = true;
            document.getElementById('analyze-btn').textContent = 'Analyzing...';
            
            try {
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ text, analysis_type: analysisType })
                });
                
                const data = await response.json();
                
                document.getElementById('text-results').style.display = 'block';
                document.getElementById('text-results-content').textContent = JSON.stringify(data, null, 2);
            } catch (error) {
                document.getElementById('text-results').style.display = 'block';
                document.getElementById('text-results-content').innerHTML = `<span class="error">Error: ${error.message}</span>`;
            } finally {
                document.getElementById('analyze-btn').disabled = false;
                document.getElementById('analyze-btn').textContent = 'Analyze Text';
            }
        });
        
        // File analysis
        document.getElementById('analyze-file-btn').addEventListener('click', async () => {
            const fileInput = document.getElementById('file-input');
            
            if (!fileInput.files || fileInput.files.length === 0) {
                alert('Please select a file to analyze');
                return;
            }
            
            const file = fileInput.files[0];
            const formData = new FormData();
            formData.append('file', file);
            
            // Add analysis types
            const analysisTypes = [];
            if (document.getElementById('sentiment-check').checked) analysisTypes.push('sentiment');
            if (document.getElementById('clarity-check').checked) analysisTypes.push('clarity');
            if (document.getElementById('temporality-check').checked) analysisTypes.push('temporality');
            if (document.getElementById('topics-check').checked) analysisTypes.push('topics');
            
            analysisTypes.forEach(type => {
                formData.append('analysis_types', type);
            });
            
            // Add options
            formData.append('generate_charts', document.getElementById('charts-check').checked);
            formData.append('generate_report', document.getElementById('report-check').checked);
            
            document.getElementById('analyze-file-btn').disabled = true;
            document.getElementById('analyze-file-btn').textContent = 'Analyzing...';
            
            try {
                const response = await fetch('/api/analyze_file', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                // Display results
                document.getElementById('file-results').style.display = 'block';
                
                let resultsHtml = `<p>Analyzed ${data.segments_analyzed} segments</p>`;
                
                // Add links to result files
                resultsHtml += '<h3>Result Files</h3><ul>';
                
                if (data.result_files.json) {
                    resultsHtml += `<li><a href="/output/${data.result_files.json}" target="_blank">JSON Results</a></li>`;
                }
                
                if (data.result_files.csv) {
                    resultsHtml += `<li><a href="/output/${data.result_files.csv}" target="_blank">CSV Results</a></li>`;
                }
                
                if (data.result_files.report) {
                    resultsHtml += `<li><a href="/output/${data.result_files.report}" target="_blank">Executive Report</a></li>`;
                }
                
                resultsHtml += '</ul>';
                
                // Add charts if available
                if (data.result_files.charts && Object.keys(data.result_files.charts).length > 0) {
                    resultsHtml += '<h3>Charts</h3><div class="charts">';
                    
                    for (const [chartType, chartFile] of Object.entries(data.result_files.charts)) {
                        resultsHtml += `
                            <div class="chart">
                                <h4>${chartType.charAt(0).toUpperCase() + chartType.slice(1)}</h4>
                                <a href="/output/${chartFile}" target="_blank">
                                    <img src="/output/${chartFile}" alt="${chartType} chart" style="max-width: 100%;">
                                </a>
                            </div>
                        `;
                    }
                    
                    resultsHtml += '</div>';
                }
                
                document.getElementById('file-results-content').innerHTML = resultsHtml;
            } catch (error) {
                document.getElementById('file-results').style.display = 'block';
                document.getElementById('file-results-content').innerHTML = `<span class="error">Error: ${error.message}</span>`;
            } finally {
                document.getElementById('analyze-file-btn').disabled = false;
                document.getElementById('analyze-file-btn').textContent = 'Analyze File';
            }
        });
    </script>
</body>
</html>
EOL
fi

echo "Initialization complete!"
echo "To run the web application: python run_analysis.py --web"
echo "To analyze sample files: python run_analysis.py"
echo "To test the system: python test_system.py"

