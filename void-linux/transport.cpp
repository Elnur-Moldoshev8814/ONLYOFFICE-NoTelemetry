#include "FileTransporter_private.h"
#include <atomic>
#include <cstdlib>
#include <iostream>

// The fixture never owns a file. Any attempted cleanup is a test failure.
bool NSFile::CFileBinary::Remove(const std::wstring&) { std::abort(); }

int main() {
    using NSNetwork::NSFileTransport::CFileTransporter_private;
    const std::wstring url = L"https://example.invalid/offline";
    const unsigned char bytes[] = "test";
    CFileTransporter_private down(url, false);
    CFileTransporter_private data(url, bytes, 4);
    CFileTransporter_private file(url, std::wstring(L"unused"));
    for (auto *transfer : {&down, &data, &file}) {
        std::atomic<int> errors{0};
        auto *backend = transfer->GetInternal();
        backend->m_func_onComplete = [&](int result) {
            if (!result) std::abort();
            ++errors;
        };
        if (transfer->TransferSync() || errors != 1 || transfer->IsFileDownloaded()) return 1;
        if (!backend->DownloadFile() || !backend->UploadData() || !backend->UploadFile()) return 2;
    }
    std::cout << "Linux transfer worker rejected all three operations\n";
}
