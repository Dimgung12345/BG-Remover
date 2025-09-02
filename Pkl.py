import requests
import os
from typing import Optional, Dict, Any

class BackgroundRemover:
    """
    A Python model for removing image backgrounds using the remove.bg API.
    """
    
    def __init__(self, api_key: str = "oVoeySyrANeujhkkXACLpaiV"):
        """
        Initialize the BackgroundRemover with API credentials.
        
        Args:
            api_key: The remove.bg API key
        """
        self.api_key = api_key
        self.api_url = "https://api.remove.bg/v1.0/removebg"
        self.session = requests.Session()
        self.session.headers.update({"X-Api-Key": self.api_key})
    
    def remove_background(self, 
                         input_image_path: str, 
                         output_image_path: str,
                         size: str = "auto",
                         format: str = "png",
                         crop: bool = False) -> Dict[str, Any]:
        """
        Remove background from an image.
        
        Args:
            input_image_path: Path to the input image
            output_image_path: Path where the output image will be saved
            size: Output size ("auto", "preview", "regular", "hd", "full")
            format: Output format ("png", "jpg", "zip")
            crop: Whether to crop the image to remove empty space
            
        Returns:
            Dictionary with success status and message
        """
        if not os.path.isfile(input_image_path):
            return {
                "success": False,
                "message": f"Input file does not exist: {input_image_path}",
                "status_code": None
            }
        
        try:
            with open(input_image_path, "rb") as image_file:
                response = self.session.post(
                    self.api_url,
                    files={"image_file": image_file},
                    data={
                        "size": size,
                        "format": format,
                        "crop": "true" if crop else "false"
                    }
                )
            
            if response.status_code == 200:
                with open(output_image_path, "wb") as out_file:
                    out_file.write(response.content)
                return {
                    "success": True,
                    "message": f"Background removed successfully. Saved to {output_image_path}",
                    "status_code": response.status_code,
                    "output_path": output_image_path
                }
            else:
                return {
                    "success": False,
                    "message": f"API Error: {response.status_code} - {response.text}",
                    "status_code": response.status_code
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Exception occurred: {str(e)}",
                "status_code": None
            }
    
    def remove_background_from_url(self,
                                  image_url: str,
                                  output_image_path: str,
                                  size: str = "auto",
                                  format: str = "png",
                                  crop: bool = False) -> Dict[str, Any]:
        """
        Remove background from an image URL.
        
        Args:
            image_url: URL of the image to process
            output_image_path: Path where the output image will be saved
            size: Output size
            format: Output format
            crop: Whether to crop the image
            
        Returns:
            Dictionary with success status and message
        """
        try:
            response = self.session.post(
                self.api_url,
                data={
                    "image_url": image_url,
                    "size": size,
                    "format": format,
                    "crop": "true" if crop else "false"
                }
            )
            
            if response.status_code == 200:
                with open(output_image_path, "wb") as out_file:
                    out_file.write(response.content)
                return {
                    "success": True,
                    "message": f"Background removed successfully. Saved to {output_image_path}",
                    "status_code": response.status_code,
                    "output_path": output_image_path
                }
            else:
                return {
                    "success": False,
                    "message": f"API Error: {response.status_code} - {response.text}",
                    "status_code": response.status_code
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Exception occurred: {str(e)}",
                "status_code": None
            }
    
    def get_api_usage(self) -> Dict[str, Any]:
        """
        Get API usage information.
        
        Returns:
            Dictionary with API usage information
        """
        try:
            response = self.session.get("https://api.remove.bg/v1.0/account")
            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json(),
                    "status_code": response.status_code
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to get API usage: {response.status_code}",
                    "status_code": response.status_code
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"Exception occurred: {str(e)}",
                "status_code": None
            }

# Example usage and utility functions
def process_image(input_path: str, output_path: str) -> bool:
    """
    Simple utility function to remove background from an image.
    
    Args:
        input_path: Path to input image
        output_path: Path to save output image
        
    Returns:
        True if successful, False otherwise
    """
    remover = BackgroundRemover()
    result = remover.remove_background(input_path, output_path)
    print(result["message"])
    return result["success"]

def batch_process(input_dir: str, output_dir: str) -> Dict[str, Any]:
    """
    Process multiple images in a directory.
    
    Args:
        input_dir: Directory containing input images
        output_dir: Directory to save processed images
        
    Returns:
        Dictionary with batch processing results
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    remover = BackgroundRemover()
    results = []
    
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp')
    
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(supported_formats):
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, f"bg_removed_{filename}")
            
            result = remover.remove_background(input_path, output_path)
            result["filename"] = filename
            results.append(result)
    
    successful = sum(1 for r in results if r["success"])
    return {
        "total_processed": len(results),
        "successful": successful,
        "failed": len(results) - successful,
        "results": results
    }

if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) == 3:
        input_path = sys.argv[1]
        output_path = sys.argv[2]
        process_image(input_path, output_path)
    else:
        print("Usage: python Pkl.py <input_image_path> <output_image_path>")
        print("Or use the BackgroundRemover class in your code:")
        print("from Pkl import BackgroundRemover")
        print("remover = BackgroundRemover()")
        print("result = remover.remove_background('input.jpg', 'output.png')")
