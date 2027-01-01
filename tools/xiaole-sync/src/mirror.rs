use anyhow::{Context, Result, ensure};
use std::{
    ffi::{CString, c_char, c_int, c_uchar, c_void},
    path::PathBuf,
    ptr::{self, NonNull},
    slice,
};

#[link(name = "winsqlite3", kind = "raw-dylib")]
unsafe extern "C" {
    fn sqlite3_open_v2(
        name: *const c_char,
        db: *mut *mut c_void,
        flags: c_int,
        vfs: *const c_char,
    ) -> c_int;
    fn sqlite3_close(db: *mut c_void) -> c_int;
    fn sqlite3_prepare_v2(
        db: *mut c_void,
        sql: *const c_char,
        len: c_int,
        statement: *mut *mut c_void,
        tail: *mut *const c_char,
    ) -> c_int;
    fn sqlite3_step(statement: *mut c_void) -> c_int;
    fn sqlite3_column_text(statement: *mut c_void, column: c_int) -> *const c_uchar;
    fn sqlite3_column_bytes(statement: *mut c_void, column: c_int) -> c_int;
    fn sqlite3_finalize(statement: *mut c_void) -> c_int;
}

struct Database(NonNull<c_void>);
impl Drop for Database {
    fn drop(&mut self) {
        unsafe { sqlite3_close(self.0.as_ptr()) };
    }
}

struct Statement(NonNull<c_void>);
impl Drop for Statement {
    fn drop(&mut self) {
        unsafe { sqlite3_finalize(self.0.as_ptr()) };
    }
}

pub(super) fn active_mirrors() -> Result<Vec<PathBuf>> {
    const SQLITE_OK: c_int = 0;
    const SQLITE_OPEN_READONLY: c_int = 1;
    const SQLITE_ROW: c_int = 100;
    const SQLITE_DONE: c_int = 101;

    let settings = dirs::data_local_dir()
        .context("无法定位 Windows 本机应用目录")?
        .join("Google/DriveFS/root_preference_sqlite.db");
    let name = CString::new(
        settings
            .to_str()
            .context("Google Drive 设置路径须为 Unicode")?,
    )?;
    let mut database = ptr::null_mut();
    // SQLite owns the returned handles. The guards close them in statement-before-database order.
    let status = unsafe {
        sqlite3_open_v2(
            name.as_ptr(),
            &mut database,
            SQLITE_OPEN_READONLY,
            ptr::null(),
        )
    };
    let database = NonNull::new(database).map(Database);
    ensure!(
        status == SQLITE_OK,
        "无法读取 Google Drive 镜像设置（SQLite {status}）"
    );
    let database = database.context("Google Drive 设置数据库未打开")?;
    let query = c"SELECT last_seen_absolute_path FROM roots WHERE is_my_drive = 1 AND one_shot = 0 AND state = 2";
    let mut statement = ptr::null_mut();
    // DriveFS 的 roots 表记录已启用的「我的云端硬盘」本地镜像位置。
    let status = unsafe {
        sqlite3_prepare_v2(
            database.0.as_ptr(),
            query.as_ptr(),
            -1,
            &mut statement,
            ptr::null_mut(),
        )
    };
    ensure!(
        status == SQLITE_OK,
        "无法查询 Google Drive 镜像路径（SQLite {status}）"
    );
    let statement = Statement(NonNull::new(statement).context("Google Drive 设置查询未打开")?);
    let pointer = statement.0.as_ptr();
    let mut roots = Vec::new();
    loop {
        let status = unsafe { sqlite3_step(pointer) };
        if status == SQLITE_DONE {
            break;
        }
        ensure!(
            status == SQLITE_ROW,
            "Google Drive 镜像清单不完整（SQLite {status}）"
        );
        let text = unsafe { sqlite3_column_text(pointer, 0) };
        let length = unsafe { sqlite3_column_bytes(pointer, 0) };
        ensure!(!text.is_null() && length > 0, "Google Drive 未记录镜像目录");
        // Copy the text before stepping, which invalidates SQLite's returned column buffer.
        let path = PathBuf::from(std::str::from_utf8(unsafe {
            slice::from_raw_parts(text, length as usize)
        })?);
        if path.is_absolute() && path.is_dir() {
            roots.push(path.canonicalize()?);
        }
    }
    roots.sort();
    roots.dedup();
    ensure!(!roots.is_empty(), "Google Drive 本地镜像目录尚不可用");
    Ok(roots)
}
