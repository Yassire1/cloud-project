import os
from datetime import datetime, timedelta
from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from azure.core.exceptions import ResourceExistsError
from azure.identity import DefaultAzureCredential

def get_blob_service_client():
    """Initialize Azure Blob Storage client."""
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    
    if not connection_string:
        raise ValueError("Azure Storage connection string not configured")
    
    return BlobServiceClient.from_connection_string(connection_string)

def get_container_client(container_name: str = None):
    """Get container client and create if not exists."""
    if not container_name:
        container_name = os.getenv("AZURE_STORAGE_CONTAINER_NAME", "prescriptions")
    
    blob_service_client = get_blob_service_client()
    container_client = blob_service_client.get_container_client(container_name)
    
    try:
        container_client.create_container()
    except ResourceExistsError:
        pass
        
    return container_client

def upload_file_to_blob(file_content: bytes, file_name: str, content_type: str) -> str:
    """Upload file to Azure Blob Storage and return URL."""
    try:
        container_client = get_container_client()
        
        # Add timestamp to filename to ensure uniqueness
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        blob_name = f"{timestamp}_{file_name}"
        
        # Upload the blob
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(
            file_content,
            content_type=content_type,
            metadata={"uploaded_at": datetime.utcnow().isoformat()}
        )
        
        # Generate SAS URL (valid for 2 hours to ensure cleanup has margin)
        blob_url = generate_blob_url_with_sas(blob_name, hours=2)
        
        return blob_url
    
    except Exception as e:
        raise Exception(f"Error uploading to blob storage: {str(e)}")

def generate_blob_url_with_sas(blob_name: str, hours: int = 2) -> str:
    """Generate a blob URL with SAS token."""
    try:
        container_client = get_container_client()
        blob_client = container_client.get_blob_client(blob_name)
        
        # Get account key from connection string
        connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        account_key = None
        account_name = None
        
        for item in connection_string.split(";"):
            if "AccountKey=" in item:
                account_key = item.split("AccountKey=")[1]
            if "AccountName=" in item:
                account_name = item.split("AccountName=")[1]
        
        # Generate SAS token
        sas_token = generate_blob_sas(
            account_name=account_name,
            container_name=container_client.container_name,
            blob_name=blob_name,
            account_key=account_key,
            permission=BlobSasPermissions(read=True),
            expiry=datetime.utcnow() + timedelta(hours=hours)
        )
        
        blob_url = f"{blob_client.url}?{sas_token}"
        return blob_url
    
    except Exception as e:
        raise Exception(f"Error generating SAS URL: {str(e)}")

def delete_old_blobs(hours: int = 1):
    """Delete blobs older than specified hours."""
    try:
        container_client = get_container_client()
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        deleted_count = 0
        for blob in container_client.list_blobs():
            if blob.last_modified.replace(tzinfo=None) < cutoff_time:
                container_client.delete_blob(blob.name)
                deleted_count += 1
        
        return deleted_count
    
    except Exception as e:
        raise Exception(f"Error deleting old blobs: {str(e)}")
