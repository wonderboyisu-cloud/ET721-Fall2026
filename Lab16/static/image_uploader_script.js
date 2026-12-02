// upload image

document.querySelector('#uploadForm').addEventListener('submit',
    function(e){
        e.preventDefault()

        const fileInput = document.querySelector('#imageInput')
        const message = document.querySelector("#message")

        // if no file was uploaded
        if(!fileInput.files.length){
            message.style.color = 'red'   
            message.innerHTML = "<b>Please select an image</b>"
            return;
        }

        // if a file was uploaded
        const formData = new FormData()
        formData.append('image', fileInput.files[0])

        fetch('/upload', {   
            method : 'POST',
            body: formData,
        })
        
        .then(response => response.json())
        .then(data => {
            if (data.message){
                // show server success message
                message.innerHTML = data.message
                message.style.color = 'green'   
                
                // reload page after short delay
                setTimeout(()=> {
                    location.reload()

                }, 1000)

            }
            else{
                message.innerHTML = data.error || "Upload failed"
                message.style.color = 'red'
            }

        })
        .catch(error => {
            console.error("Error", error)
            message.innerHTML = "Upload Failed!"
            message.style.color = 'red'
        })

    })

// delete image
function deleteimage(id){
    fetch(`/delete/${id}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if(data.message) {
            // show server success message
            document.querySelector(`#image-${id}`).remove()

        }
        else{
            alert(data.error || "Delete Failed")
        }

    })
    .catch(error => {
        console.error('Error', error)
        alert("Delete Failed!")
    })

}