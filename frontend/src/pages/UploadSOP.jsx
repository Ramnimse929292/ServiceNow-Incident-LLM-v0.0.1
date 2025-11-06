import { useState, useEffect } from 'react'
import axios from 'axios'
import { Upload, File, CheckCircle, AlertCircle, Loader2, FileText } from 'lucide-react'

const UploadSOP = () => {
  const [file, setFile] = useState(null)
  const [category, setCategory] = useState('')
  const [tags, setTags] = useState('')
  const [uploading, setUploading] = useState(false)
  const [uploadResult, setUploadResult] = useState(null)
  const [sopFiles, setSopFiles] = useState([])
  const [loadingFiles, setLoadingFiles] = useState(true)
  
  useEffect(() => {
    fetchSopFiles()
  }, [])
  
  const fetchSopFiles = async () => {
    try {
      setLoadingFiles(true)
      const response = await axios.get('/api/sop-files')
      setSopFiles(response.data.files)
    } catch (err) {
      console.error('Error fetching SOP files:', err)
    } finally {
      setLoadingFiles(false)
    }
  }
  
  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
      if (validTypes.includes(selectedFile.type)) {
        setFile(selectedFile)
        setUploadResult(null)
      } else {
        setUploadResult({
          success: false,
          message: 'Invalid file type. Please upload PDF, DOCX, or TXT files.'
        })
        setFile(null)
      }
    }
  }
  
  const handleUpload = async (e) => {
    e.preventDefault()
    if (!file) return
    
    const formData = new FormData()
    formData.append('file', file)
    formData.append('category', category || 'General')
    formData.append('tags', tags)
    
    try {
      setUploading(true)
      const response = await axios.post('/api/upload-sop', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      
      setUploadResult({
        success: true,
        message: `Successfully uploaded ${response.data.file_name}. Created ${response.data.chunks_created} chunks.`
      })
      
      // Reset form
      setFile(null)
      setCategory('')
      setTags('')
      
      // Refresh file list
      fetchSopFiles()
    } catch (err) {
      setUploadResult({
        success: false,
        message: err.response?.data?.error || 'Failed to upload file. Please try again.'
      })
    } finally {
      setUploading(false)
    }
  }
  
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="gradient-bg rounded-2xl p-8 text-center shadow-2xl">
        <h1 className="text-4xl font-bold mb-2">Upload SOP Document</h1>
        <p className="text-lg opacity-90">Enhance the AI assistant's knowledge base</p>
      </div>
      
      {/* Info Box */}
      <div className="card bg-blue-500/10 border-blue-500">
        <div className="flex items-start space-x-3">
          <AlertCircle className="w-6 h-6 text-blue-400 flex-shrink-0 mt-1" />
          <div>
            <h3 className="font-semibold text-blue-400 mb-1">Upload Standard Operating Procedures</h3>
            <p className="text-gray-300">
              Upload SOP documents to enhance the AI assistant's knowledge base. 
              Supported formats: PDF, DOCX, TXT
            </p>
          </div>
        </div>
      </div>
      
      {/* Upload Form */}
      <div className="card">
        <h2 className="text-2xl font-bold mb-6">Upload New Document</h2>
        
        <form onSubmit={handleUpload} className="space-y-6">
          {/* File Upload */}
          <div>
            <label className="block text-sm font-medium mb-2">Choose File</label>
            <div className="relative">
              <input
                type="file"
                onChange={handleFileChange}
                accept=".pdf,.docx,.txt"
                className="hidden"
                id="file-upload"
              />
              <label
                htmlFor="file-upload"
                className="flex items-center justify-center w-full h-32 border-2 border-dashed border-primary-500 rounded-lg cursor-pointer hover:bg-primary-500/5 transition-all"
              >
                <div className="text-center">
                  <Upload className="w-12 h-12 mx-auto mb-2 text-primary-400" />
                  <p className="text-gray-300">
                    {file ? file.name : 'Click to upload or drag and drop'}
                  </p>
                  <p className="text-sm text-gray-500 mt-1">PDF, DOCX, or TXT</p>
                </div>
              </label>
            </div>
            
            {file && (
              <div className="mt-4 bg-gray-800/50 rounded-lg p-4 flex items-center space-x-3">
                <File className="w-8 h-8 text-primary-400" />
                <div className="flex-1">
                  <p className="font-semibold">{file.name}</p>
                  <p className="text-sm text-gray-400">{(file.size / 1024).toFixed(2)} KB</p>
                </div>
              </div>
            )}
          </div>
          
          {/* Category */}
          <div>
            <label className="block text-sm font-medium mb-2">Category</label>
            <input
              type="text"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              placeholder="e.g., Network, Database, Security"
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500"
            />
          </div>
          
          {/* Tags */}
          <div>
            <label className="block text-sm font-medium mb-2">Tags (comma-separated)</label>
            <input
              type="text"
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              placeholder="e.g., troubleshooting, guide"
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500"
            />
          </div>
          
          {/* Submit Button */}
          <button
            type="submit"
            disabled={!file || uploading}
            className="btn-primary w-full flex items-center justify-center space-x-2"
          >
            {uploading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Processing...</span>
              </>
            ) : (
              <>
                <Upload className="w-5 h-5" />
                <span>Process and Upload</span>
              </>
            )}
          </button>
        </form>
        
        {/* Upload Result */}
        {uploadResult && (
          <div className={`mt-6 rounded-lg p-4 ${
            uploadResult.success 
              ? 'bg-green-500/10 border border-green-500' 
              : 'bg-red-500/10 border border-red-500'
          }`}>
            <div className="flex items-start space-x-3">
              {uploadResult.success ? (
                <CheckCircle className="w-6 h-6 text-green-400 flex-shrink-0 mt-1" />
              ) : (
                <AlertCircle className="w-6 h-6 text-red-400 flex-shrink-0 mt-1" />
              )}
              <div>
                <h4 className={`font-semibold mb-1 ${
                  uploadResult.success ? 'text-green-400' : 'text-red-400'
                }`}>
                  {uploadResult.success ? 'Success!' : 'Error'}
                </h4>
                <p className="text-gray-300">{uploadResult.message}</p>
              </div>
            </div>
          </div>
        )}
      </div>
      
      {/* Uploaded Documents */}
      <div className="card">
        <h2 className="text-2xl font-bold mb-6">Uploaded Documents</h2>
        
        {loadingFiles ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
          </div>
        ) : sopFiles.length > 0 ? (
          <div className="space-y-3">
            {sopFiles.map((file, idx) => (
              <div key={idx} className="bg-gray-800/50 rounded-lg p-4 flex items-center space-x-3">
                <FileText className="w-8 h-8 text-primary-400" />
                <div className="flex-1">
                  <p className="font-semibold">{file.name}</p>
                  <p className="text-sm text-gray-400">{file.size} KB</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12 text-gray-500">
            <FileText className="w-16 h-16 mx-auto mb-4 opacity-50" />
            <p>No documents uploaded yet</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default UploadSOP
