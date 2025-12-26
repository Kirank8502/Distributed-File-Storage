import grpc
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "generated"))

import file_pb2
import file_pb2_grpc


def upload_file(stub, filepath: str):
    filename = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        data = f.read()

    request = file_pb2.FileRequest(filename=filename, data=data)
    response = stub.Upload(request)
    print("[UPLOAD]", response.message)


def download_file(stub, filename: str, output_dir: str = "downloads"):
    os.makedirs(output_dir, exist_ok=True)
    request = file_pb2.FileName(filename=filename)
    try:
        response = stub.Download(request)
        if response.data:
            output_path = os.path.join(output_dir, filename)
            with open(output_path, "wb") as f:
                f.write(response.data)
            print("[DOWNLOAD]", response.message)
            print(f"Saved to {output_path}")
        else:
            print("[DOWNLOAD] No data received.")
    except grpc.RpcError as e:
        print(f"[ERROR] {e.details()} (code: {e.code()})")


def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python client.py upload <path-to-file>")
        print("  python client.py download <filename>")
        sys.exit(1)

    command = sys.argv[1]
    target = sys.argv[2]

    with grpc.insecure_channel("localhost:50051") as channel:
        stub = file_pb2_grpc.StorageStub(channel)

        if command == "upload":
            upload_file(stub, target)
        elif command == "download":
            download_file(stub, target)
        else:
            print("Unknown command:", command)


if __name__ == "__main__":
    main()
