t# Face Recognition HR System Fixes - TODO

## Progress Tracking

- [x] 1. Setup logging and ensure all directories exist (paths/DB init)
- [x] 2. Make database thread-safe with locks/context managers
- [x] 3. Improve add_face and load_faces (validation, caching, limit encodings)
- [ ] 4. Refactor start_system to threaded camera with queue, fix camera init (multi-backend/index try)
- [ ] 5. Add generate_pdf_report function (reportlab)
- [ ] 6. Update GUI: threading for buttons, status labels, non-blocking
- [ ] 7. Add cleanup (DB close, camera release, pygame quit)
- [ ] 8. Fix dashboard non-blocking, add CSV export
- [ ] 9. Error handling everywhere, no bare except
- [ ] 10. Test: camera, GUI, add face, attendance log, dashboard, PDF

**Next step:** 4. Threaded camera

**Notes:** User reports camera fail - prioritize robust cap init. Windows 11.
