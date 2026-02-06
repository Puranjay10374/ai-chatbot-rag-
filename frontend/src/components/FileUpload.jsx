import { useState } from 'react';
import { uploadDocuments } from '../services/api';

function FileUpload({ workspace, onClose, onUploadComplete }) {
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [enableOCR, setEnableOCR] = useState(false);

  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const handleUpload = async () => {
    if (files.length === 0) return;

    setUploading(true);
    setProgress(0);

    try {
      const formData = new FormData();
      formData.append('workspace', workspace);
      formData.append('enable_ocr', enableOCR ? 'true' : 'false');
      files.forEach(file => formData.append('files', file));

      await uploadDocuments(formData, (progressEvent) => {
        const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        setProgress(percentCompleted);
      });

      alert('Files uploaded successfully!');
      onUploadComplete();
      onClose();
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Failed to upload files');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-surface-dark border border-white/10 rounded-2xl shadow-2xl max-w-2xl w-full p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-white">Upload Documents</h2>
          <button 
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-white transition-colors"
          >
            <span className="material-symbols-outlined">close</span>
          </button>
        </div>

        <div className="space-y-4">
          {/* File Input */}
          <div className="border-2 border-dashed border-white/10 rounded-xl p-8 text-center hover:border-primary/50 transition-colors">
            <input
              type="file"
              multiple
              onChange={handleFileChange}
              className="hidden"
              id="file-upload"
              accept=".pdf,.docx,.txt,.md,.html,.pptx"
            />
            <label htmlFor="file-upload" className="cursor-pointer">
              <span className="material-symbols-outlined text-primary text-[48px] mb-3 block">upload_file</span>
              <p className="text-white font-medium mb-1">Choose files or drag here</p>
              <p className="text-slate-400 text-sm">PDF, DOCX, TXT, MD, HTML, PPTX supported</p>
            </label>
          </div>

          {/* Selected Files */}
          {files.length > 0 && (
            <div className="space-y-2">
              <p className="text-sm text-slate-400">{files.length} file(s) selected:</p>
              <div className="max-h-32 overflow-y-auto space-y-1">
                {files.map((file, idx) => (
                  <div key={idx} className="flex items-center gap-2 px-3 py-2 bg-background-dark rounded-lg">
                    <span className="material-symbols-outlined text-primary text-[18px]">description</span>
                    <span className="text-sm text-slate-300 flex-1 truncate">{file.name}</span>
                    <span className="text-xs text-slate-500">{(file.size / 1024 / 1024).toFixed(2)} MB</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* OCR Option */}
          <label className="flex items-center gap-3 px-3 py-2 cursor-pointer">
            <input
              type="checkbox"
              checked={enableOCR}
              onChange={(e) => setEnableOCR(e.target.checked)}
              className="w-4 h-4 rounded border-white/10 bg-surface-dark text-primary focus:ring-primary"
            />
            <span className="text-sm text-slate-300">Enable OCR (Extract text from images)</span>
          </label>

          {/* Progress Bar */}
          {uploading && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Uploading...</span>
                <span className="text-primary">{progress}%</span>
              </div>
              <div className="h-2 bg-background-dark rounded-full overflow-hidden">
                <div 
                  className="h-full bg-primary transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-3 pt-4">
            <button
              onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-white/10 text-slate-300 rounded-lg hover:bg-white/5 transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleUpload}
              disabled={files.length === 0 || uploading}
              className="flex-1 px-4 py-2.5 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Uploading...' : 'Upload'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default FileUpload;
