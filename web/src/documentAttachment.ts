export const DOCUMENT_FILE_TYPES = ['pdf','docx','xlsx','pptx','odt','ods','odp','txt','csv','png','jpg','jpeg'] as const;
export const DOCUMENT_FILE_ACCEPT = DOCUMENT_FILE_TYPES.map(extension=>'.'+extension).join(',');
export const DOCUMENT_FILE_MAX_BYTES = 5 * 1024 * 1024;

export function documentFileError(file:Pick<File,'name'|'size'>): string {
 const extension=file.name.slice(file.name.lastIndexOf('.')+1).toLowerCase();
 if(!file.name.includes('.')||!(DOCUMENT_FILE_TYPES as readonly string[]).includes(extension))return 'Choose a PDF, Office document, text file, CSV, PNG, or JPEG.';
 if(!file.size||file.size>DOCUMENT_FILE_MAX_BYTES)return 'Choose a file between 1 byte and 5 MB.';
 return '';
}

export function encodeDocumentFile(file:File):Promise<{filename:string;data_base64:string}> {
 return new Promise((resolve,reject)=>{
  const reader=new FileReader();
  reader.onerror=reader.onabort=()=>reject(new Error('Could not read this file. Choose it again.'));
  reader.onload=()=>{
   const value=String(reader.result??''), separator=value.indexOf(',');
   if(separator<0){reject(new Error('Could not read this file. Choose it again.'));return}
   resolve({filename:file.name,data_base64:value.slice(separator+1)});
  };
  reader.readAsDataURL(file);
 });
}

export function documentFileSize(size:number):string {
 if(size<1024)return size+' B';
 if(size<1024*1024)return (size/1024).toFixed(1)+' KB';
 return (size/(1024*1024)).toFixed(1)+' MB';
}
