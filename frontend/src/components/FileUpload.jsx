import { useState } from 'react';
import { Upload, X, FileText, Link as LinkIcon, Loader, CheckCircle } from 'lucide-react';
import { uploadDocuments, processUrls } from '../services/api';
import '../styles/FileUpload.css';

function FileUpload({ workspace, onClose }) {
  const [files, setFiles] = useState([]);
  const [urls, setUrls] = useState('');
  const [uploading, setUploading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('files');

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    setFiles(selectedFiles);
    setError('');
  };

  const handleUploadFiles = async () => {
    if (files.length === 0) return;

    setUploading(true);
    setError('');

    try {
      await uploadDocuments(workspace, files);
      setSuccess(true);
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (err) {
      setError('Failed to upload files. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const handleProcessUrls = async () => {
    const urlList = urls.split('\n').filter(url => url.trim());
    if (urlList.length === 0) return;

    setUploading(true);
    setError('');

    try {
      await processUrls(workspace, urlList);
      setSuccess(true);
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (err) {
      setError('Failed to process URLs. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="upload-modal">
      <div className="upload-content">
        <div className="upload-header">
          <h2>Add Documents</h2>
          <button onClick={onClose} className="close-btn">
            <X size={20} />
          </button>
        </div>

        <div className="upload-tabs">
          <button
            className={`tab ${activeTab === 'files' ? 'active' : ''}`}
            onClick={() => setActiveTab('files')}
          >
            <FileText size={16} />
            Upload Files
          </button>
          <button
            className={`tab ${activeTab === 'urls' ? 'active' : ''}`}
            onClick={() => setActiveTab('urls')}
          >
            <LinkIcon size={16} />
            Add URLs
          </button>
        </div>

        {activeTab === 'files' ? (
          <div className="upload-body">
            <div className="file-input-area">
              <input
                type="file"
                id="file-input"
                multiple
                accept=".pdf,.txt,.docx,.md,.html,.pptx"
                onChange={handleFileChange}
                style={{ display: 'none' }}
              />
              <label htmlFor="file-input" className="file-input-label">
                <Upload size={32} />
                <p>Click to select files</p>
                <span>PDF, TXT, DOCX, MD, HTML, PPTX</span>
              </label>
            </div>

            {files.length > 0 && (
              <div className="file-list">
                <h3>Selected Files ({files.length})</h3>
                {files.map((file, idx) => (
                  <div key={idx} className="file-item">
                    <FileText size={16} />
                    <span>{file.name}</span>
                    <span className="file-size">
                      {(file.size / 1024).toFixed(1)} KB
                    </span>
                  </div>
                ))}
              </div>
            )}

            {error && <div className="error-message">{error}</div>}
            {success && (
              <div className="success-message">
                <CheckCircle size={16} />
                Files uploaded successfully!
              </div>
            )}

            <button
              onClick={handleUploadFiles}
              disabled={files.length === 0 || uploading}
              className="upload-btn"
            >
              {uploading ? (
                <>
                  <Loader className="spinner" size={16} />
                  Uploading...
                </>
              ) : (
                <>
                  <Upload size={16} />
                  Upload {files.length} file{files.length !== 1 ? 's' : ''}
                </>
              )}
            </button>
          </div>
        ) : (
          <div className="upload-body">
            <div className="url-input-area">
              <textarea
                placeholder="Enter URLs (one per line)&#10;&#10;https://example.com/article1&#10;https://example.com/article2"
                value={urls}
                onChange={(e) => setUrls(e.target.value)}
                rows={8}
              />
            </div>

            {error && <div className="error-message">{error}</div>}
            {success && (
              <div className="success-message">
                <CheckCircle size={16} />
                URLs processed successfully!
              </div>
            )}

            <button
              onClick={handleProcessUrls}
              disabled={!urls.trim() || uploading}
              className="upload-btn"
            >
              {uploading ? (
                <>
                  <Loader className="spinner" size={16} />
                  Processing...
                </>
              ) : (
                <>
                  <LinkIcon size={16} />
                  Process URLs
                </>
              )}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default FileUpload;
